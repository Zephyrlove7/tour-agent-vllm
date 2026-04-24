/**
 * 语音服务模块
 * 提供语音合成和播放功能
 */

const VoiceService = {
    // 配置
    CONFIG: {
        API_BASE: 'http://localhost:8080',
        DEFAULT_VOLUME: 1.0,
        CACHE_DURATION: 7 * 24 * 60 * 60 * 1000, // 7天缓存
        MAX_CACHE_SIZE: 50, // 最大缓存音频数量
        REQUEST_TIMEOUT: 30000, // 请求超时时间（毫秒）
        MAX_RETRIES: 3, // 最大重试次数
        RETRY_DELAY: 1000, // 重试延迟（毫秒）
        PLAYBACK_TIMEOUT: 10000 // 播放超时时间（毫秒）
    },

    // 状态
    state: {
        enabled: true,
        currentAudio: null,
        audioCache: new Map(),
        isPlaying: false,
        isLoading: false,
        lastError: null,
        retryCount: 0,
        playbackStartTime: 0
    },

    /**
     * 初始化语音服务
     */
    init() {
        console.log('语音服务初始化');

        // 恢复用户设置
        const savedVoiceSetting = localStorage.getItem('voice_enabled');
        if (savedVoiceSetting !== null) {
            this.state.enabled = savedVoiceSetting === 'true';
        }

        // 清理过期缓存
        this.cleanupOldCache();

        return this.state.enabled;
    },

    /**
     * 切换语音开关
     * @returns {boolean} 新的启用状态
     */
    toggle() {
        this.state.enabled = !this.state.enabled;
        localStorage.setItem('voice_enabled', this.state.enabled);

        console.log(`语音 ${this.state.enabled ? '已启用' : '已禁用'}`);

        // 如果当前正在播放且被禁用，停止播放
        if (!this.state.enabled && this.state.currentAudio) {
            this.stop();
        }

        return this.state.enabled;
    },

    /**
     * 设置语音状态
     * @param {boolean} enabled 是否启用
     */
    setEnabled(enabled) {
        this.state.enabled = enabled;
        localStorage.setItem('voice_enabled', enabled);

        if (!enabled && this.state.currentAudio) {
            this.stop();
        }
    },

    /**
     * 检查语音是否启用
     * @returns {boolean}
     */
    isEnabled() {
        return this.state.enabled;
    },

    /**
     * 播放语音
     * @param {string} audioUrl 音频URL（相对或绝对路径）
     * @param {Object} options 播放选项
     * @param {number} options.volume 音量 0-1
     * @param {Function} options.onEnd 播放结束回调
     * @param {Function} options.onError 播放错误回调
     * @returns {Promise<boolean>} 是否播放成功
     */
    async play(audioUrl, options = {}) {
        // 检查是否启用
        if (!this.state.enabled) {
            console.log('语音播放已禁用');
            if (options.onError) options.onError(new Error('语音播放已禁用'));
            return false;
        }

        // 构建完整URL
        const fullUrl = audioUrl.startsWith('http') ? audioUrl : `${this.CONFIG.API_BASE}${audioUrl}`;

        console.log(`播放语音: ${fullUrl}`);

        // 停止当前播放
        this.stop();

        // 设置加载状态
        this.state.isLoading = true;
        this.state.lastError = null;
        if (options.onLoading) options.onLoading();

        // 重试逻辑
        let lastError = null;
        for (let attempt = 0; attempt < this.CONFIG.MAX_RETRIES; attempt++) {
            if (attempt > 0) {
                console.log(`重试播放 (${attempt}/${this.CONFIG.MAX_RETRIES})...`);
                await this._sleep(this.CONFIG.RETRY_DELAY * attempt);
            }

            try {
                const success = await this._playInternal(fullUrl, options);
                if (success) {
                    this.state.isLoading = false;
                    return true;
                }
            } catch (error) {
                lastError = error;
                console.error(`播放尝试 ${attempt + 1} 失败:`, error);
            }
        }

        // 所有重试失败
        this.state.isLoading = false;
        this.state.lastError = lastError;
        console.error('语音播放失败，已重试所有次数:', lastError);

        if (options.onError) options.onError(lastError || new Error('语音播放失败'));

        // 降级方案：尝试直接使用原始URL（不缓存）
        try {
            console.log('尝试降级播放方案...');
            const audio = new Audio(fullUrl);
            audio.volume = options.volume || this.CONFIG.DEFAULT_VOLUME;

            // 设置超时
            const playPromise = audio.play();
            const timeoutPromise = new Promise((_, reject) => {
                setTimeout(() => reject(new Error('播放超时')), this.CONFIG.PLAYBACK_TIMEOUT);
            });

            await Promise.race([playPromise, timeoutPromise]);

            this.state.currentAudio = audio;
            this.state.isPlaying = true;
            this.state.playbackStartTime = Date.now();

            // 设置事件监听器
            audio.addEventListener('ended', () => {
                this.state.isPlaying = false;
                if (options.onEnd) options.onEnd();
                console.log('语音播放完成');
            });

            audio.addEventListener('error', (e) => {
                console.error('降级播放错误:', e);
                this.state.isPlaying = false;
                if (options.onError) options.onError(e);
            });

            console.log('降级播放成功');
            return true;
        } catch (fallbackError) {
            console.error('降级播放也失败:', fallbackError);
            return false;
        }
    },

    /**
     * 停止当前播放的语音
     */
    /**
     * 内部播放实现
     * @private
     */
    async _playInternal(fullUrl, options = {}) {
        // 检查缓存
        const cacheKey = fullUrl;
        let cacheEntry = this.state.audioCache.get(cacheKey);

        if (!cacheEntry || !cacheEntry.url) {
            // 获取音频数据（带超时）
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), this.CONFIG.REQUEST_TIMEOUT);

            try {
                const response = await fetch(fullUrl, {
                    signal: controller.signal
                });

                clearTimeout(timeoutId);

                if (!response.ok) {
                    throw new Error(`音频请求失败: ${response.status} ${response.statusText}`);
                }

                const audioBlob = await response.blob();

                // 创建对象URL（用于缓存）
                const audioBlobUrl = URL.createObjectURL(audioBlob);

                // 添加到缓存（先清理旧缓存）
                this._enforceCacheLimit();

                cacheEntry = {
                    url: audioBlobUrl,
                    timestamp: Date.now(),
                    size: audioBlob.size
                };

                this.state.audioCache.set(cacheKey, cacheEntry);

                console.log(`音频已缓存: ${cacheKey} (${audioBlob.size}字节)`);
            } catch (error) {
                clearTimeout(timeoutId);
                throw error;
            }
        }

        // 创建音频元素
        const audio = new Audio(cacheEntry.url);
        audio.volume = options.volume || this.CONFIG.DEFAULT_VOLUME;

        // 设置事件监听器
        audio.addEventListener('ended', () => {
            this.state.isPlaying = false;
            this.state.playbackStartTime = 0;
            if (options.onEnd) options.onEnd();
            console.log('语音播放完成');
        });

        audio.addEventListener('error', (e) => {
            console.error('语音播放错误:', e);
            this.state.isPlaying = false;
            this.state.playbackStartTime = 0;
            if (options.onError) options.onError(e);
        });

        audio.addEventListener('canplaythrough', () => {
            console.log(`音频已加载，时长: ${audio.duration.toFixed(2)}秒`);
        });

        // 开始播放（带超时）
        this.state.playbackStartTime = Date.now();
        const playPromise = audio.play();
        const timeoutPromise = new Promise((_, reject) => {
            setTimeout(() => reject(new Error('播放超时')), this.CONFIG.PLAYBACK_TIMEOUT);
        });

        await Promise.race([playPromise, timeoutPromise]);

        this.state.currentAudio = audio;
        this.state.isPlaying = true;

        console.log('语音开始播放');
        return true;
    },

    /**
     * 强制缓存限制，删除最旧的缓存项
     * @private
     */
    _enforceCacheLimit() {
        if (this.state.audioCache.size <= this.CONFIG.MAX_CACHE_SIZE) {
            return;
        }

        // 按时间戳排序，删除最旧的
        const entries = Array.from(this.state.audioCache.entries());
        entries.sort((a, b) => a[1].timestamp - b[1].timestamp);

        const toRemove = entries.slice(0, entries.length - this.CONFIG.MAX_CACHE_SIZE);
        for (const [key, value] of toRemove) {
            URL.revokeObjectURL(value.url);
            this.state.audioCache.delete(key);
            console.log(`清理缓存: ${key}`);
        }

        console.log(`缓存清理完成，移除了 ${toRemove.length} 个旧条目`);
    },

    /**
     * 睡眠函数
     * @private
     */
    _sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    },

    stop() {
        if (this.state.currentAudio) {
            try {
                this.state.currentAudio.pause();
                this.state.currentAudio.currentTime = 0;
                this.state.currentAudio = null;
                this.state.isPlaying = false;
                console.log('语音已停止');
            } catch (error) {
                console.error('停止语音时出错:', error);
            }
        }
    },

    /**
     * 是否正在播放
     * @returns {boolean}
     */
    isPlaying() {
        return this.state.isPlaying;
    },

    /**
     * 直接调用语音合成API
     * @param {string} text 要合成的文本
     * @param {string} agentId 智能体ID
     * @param {Object} options 合成选项
     * @returns {Promise<string|null>} 音频URL或null
     */
    async synthesize(text, agentId, options = {}) {
        // 参数验证
        if (!text || !text.trim()) {
            console.error('语音合成失败: 文本内容不能为空');
            return null;
        }

        if (!agentId) {
            console.error('语音合成失败: 智能体ID不能为空');
            return null;
        }

        text = text.trim();

        // 重试逻辑
        let lastError = null;
        for (let attempt = 0; attempt < this.CONFIG.MAX_RETRIES; attempt++) {
            if (attempt > 0) {
                console.log(`重试语音合成 (${attempt}/${this.CONFIG.MAX_RETRIES})...`);
                await this._sleep(this.CONFIG.RETRY_DELAY * attempt);
            }

            try {
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), this.CONFIG.REQUEST_TIMEOUT);

                const response = await fetch(`${this.CONFIG.API_BASE}/api/voice/synthesize`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: text,
                        agent_id: agentId,
                        speed: options.speed || 5,
                        pitch: options.pitch || 5,
                        volume: options.volume || 5
                    }),
                    signal: controller.signal
                });

                clearTimeout(timeoutId);

                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`语音合成请求失败: ${response.status} ${response.statusText} - ${errorText}`);
                }

                const data = await response.json();

                if (data.audio_url) {
                    console.log(`语音合成成功: 文本长度=${text.length}, 音频URL=${data.audio_url}`);
                    return data.audio_url;
                } else {
                    throw new Error(`语音合成API返回无效数据: ${JSON.stringify(data)}`);
                }
            } catch (error) {
                lastError = error;
                console.error(`语音合成尝试 ${attempt + 1} 失败:`, error);

                // 如果是网络错误或超时，继续重试
                if (error.name === 'AbortError' || error.name === 'TypeError') {
                    continue;
                }

                // 其他错误（如API错误）不重试
                break;
            }
        }

        console.error('语音合成失败，已重试所有次数:', lastError);
        return null;
    },

    /**
     * 合成并播放文本
     * @param {string} text 要合成的文本
     * @param {string} agentId 智能体ID
     * @param {Object} options 选项
     * @returns {Promise<boolean>} 是否成功
     */
    async synthesizeAndPlay(text, agentId, options = {}) {
        if (!this.state.enabled) {
            console.log('语音播放已禁用');
            return false;
        }

        // 显示加载状态
        if (options.onLoading) options.onLoading();

        try {
            // 合成语音
            const audioUrl = await this.synthesize(text, agentId, options);

            if (!audioUrl) {
                throw new Error('语音合成失败');
            }

            // 播放语音
            const success = await this.play(audioUrl, options);

            if (options.onComplete) options.onComplete(success);
            return success;

        } catch (error) {
            console.error('合成并播放失败:', error);

            if (options.onError) options.onError(error);
            return false;
        }
    },

    /**
     * 清理过期缓存
     */
    cleanupOldCache() {
        const now = Date.now();
        const expiredKeys = [];

        for (const [key, value] of this.state.audioCache.entries()) {
            if (now - value.timestamp > this.CONFIG.CACHE_DURATION) {
                // 释放对象URL
                URL.revokeObjectURL(value.url);
                expiredKeys.push(key);
            }
        }

        // 删除过期条目
        expiredKeys.forEach(key => {
            this.state.audioCache.delete(key);
        });

        if (expiredKeys.length > 0) {
            console.log(`清理了 ${expiredKeys.length} 个过期音频缓存`);
        }
    },

    /**
     * 清理所有缓存
     */
    clearCache() {
        // 释放所有对象URL
        for (const value of this.state.audioCache.values()) {
            URL.revokeObjectURL(value.url);
        }

        this.state.audioCache.clear();
        console.log('音频缓存已清空');
    },

    /**
     * 获取缓存统计信息
     * @returns {Object} 缓存统计
     */
    getCacheStats() {
        // 计算缓存总大小
        let totalSize = 0;
        for (const entry of this.state.audioCache.values()) {
            totalSize += entry.size || 0;
        }

        return {
            count: this.state.audioCache.size,
            enabled: this.state.enabled,
            isPlaying: this.state.isPlaying,
            isLoading: this.state.isLoading,
            lastError: this.state.lastError?.message || null,
            retryCount: this.state.retryCount,
            maxCacheSize: this.CONFIG.MAX_CACHE_SIZE,
            cacheSizeBytes: totalSize,
            cacheSizeMB: (totalSize / (1024 * 1024)).toFixed(2)
        };
    }
};

// 自动初始化
document.addEventListener('DOMContentLoaded', () => {
    VoiceService.init();
    console.log('语音服务已就绪');
});