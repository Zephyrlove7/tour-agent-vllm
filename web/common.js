// 通用工具类：权限、存储、页面跳转、用户管理 + LLM调用
const Common = {
  // 存储键名定义
  KEYS: {
    USERS: 'travel_users',       // 所有用户（会员）
    SPOTS: 'travel_spots',       // 景点数据
    FOODS: 'travel_foods',       // 美食数据
    PATHS: 'travel_paths',       // 路径数据
    AGENTS: 'travel_agents',     // 智能体/知识库数据
    // 注意：与 index.html / visitor.html / admin.html 保持一致
    LOGIN_USER: 'travel_login_user'   // 当前登录用户（会员）
  },

  // LLM接口配置（核心新增：大模型接口地址）
  LLM_CONFIG: {
    API_URL: 'http://localhost:8080/api/llm/chat', // 后端LLM接口地址
    TIMEOUT: 30000, // 请求超时时间30秒
    DEFAULT_PROMPT: '你是专业的旅游攻略助手，根据用户提供的景点名称，生成详细、实用、有条理的旅游攻略，包含：1.核心游玩路线（按时间规划）；2.当地必吃美食；3.游玩注意事项；4.特色体验建议。语言通俗易懂，适合普通游客阅读。'
  },

  // 初始化默认数据（无数据时自动创建）
  initDefaultData() {
    // 1. 初始化管理员用户（默认账号：admin，密码：123456）
    if (!localStorage.getItem(this.KEYS.USERS)) {
      const defaultUsers = [
        // 与 index.html 默认管理员密码保持一致
        { id: 1, username: 'admin', password: 'admin123', role: 'admin', status: 'normal' },
        { id: 2, username: 'user1', password: '123456', role: 'member', status: 'normal' }
      ];
      localStorage.setItem(this.KEYS.USERS, JSON.stringify(defaultUsers));
    }

    // 2. 初始化景点/美食/路径（保留之前的默认数据）
    if (!localStorage.getItem(this.KEYS.SPOTS)) {
      const defaultSpots = [
        { id: 1, name: '玉龙雪山', city: '云南丽江', desc: '纳西族心中的神山，终年积雪' },
        { id: 2, name: '故宫', city: '北京', desc: '明清两代皇家宫殿，见证600年历史' },
        { id: 3, name: '成都大熊猫基地', city: '四川成都', desc: '全球最大的大熊猫保护研究基地' }
      ];
      localStorage.setItem(this.KEYS.SPOTS, JSON.stringify(defaultSpots));
    }

    // 3. 初始化智能体/知识库
    if (!localStorage.getItem(this.KEYS.AGENTS)) {
      const defaultAgents = [
        { id: 1, name: '旅游攻略智能体', prompt: '根据用户输入的景点名，生成详细的旅游攻略，包括路线、美食、注意事项', knowledge: '玉龙雪山：海拔5596米，需注意高反；故宫：周一闭馆，建议提前预约；成都大熊猫基地：上午9点熊猫最活跃' }
      ];
      localStorage.setItem(this.KEYS.AGENTS, JSON.stringify(defaultAgents));
    }

    // 4. 初始化美食/路径（省略，保留之前的默认数据）
    if (!localStorage.getItem(this.KEYS.FOODS)) {
      const defaultFoods = [
        { id: 1, city: '云南丽江', foods: '纳西烤肉、鸡豆凉粉、腊排骨火锅' },
        { id: 2, city: '北京', foods: '北京烤鸭、炸酱面、卤煮火烧' },
        { id: 3, city: '四川成都', foods: '火锅、串串香、龙抄手' }
      ];
      localStorage.setItem(this.KEYS.FOODS, JSON.stringify(defaultFoods));
    }
    if (!localStorage.getItem(this.KEYS.PATHS)) {
      const defaultPaths = [
        { id: 1, spotName: '玉龙雪山', content: '早：冰川公园 → 午：蓝月谷 → 晚：丽江古城' },
        { id: 2, spotName: '故宫', content: '午：午门 → 中：太和殿 → 晚：景山公园俯瞰全景' }
      ];
      localStorage.setItem(this.KEYS.PATHS, JSON.stringify(defaultPaths));
    }
  },

  // 检查登录状态（返回当前登录用户，无则返回null）
  checkLogin() {
    const loginUser = JSON.parse(localStorage.getItem(this.KEYS.LOGIN_USER) || 'null');
    return loginUser;
  },

  // 检查权限：是否为会员/管理员（用于攻略服务）
  checkMemberAuth() {
    const loginUser = this.checkLogin();
    // 未登录 → 无权限；已登录但被封禁 → 无权限；管理员/会员 → 有权限
    if (!loginUser) return { hasAuth: false, msg: '请先登录会员账号' };
    if (loginUser.status === 'banned') return { hasAuth: false, msg: '账号已被封禁，无法使用攻略服务' };
    return { hasAuth: true, user: loginUser };
  },

  // 登录验证
  login(username, password) {
    this.initDefaultData();
    const users = JSON.parse(localStorage.getItem(this.KEYS.USERS) || '[]');
    const user = users.find(u => u.username === username && u.password === password);
    if (!user) return { success: false, msg: '账号或密码错误' };
    if (user.status === 'banned') return { success: false, msg: '账号已被封禁，无法登录' };
    // 登录成功，存储当前用户
    localStorage.setItem(this.KEYS.LOGIN_USER, JSON.stringify(user));
    return { success: true, user };
  },

  // 退出登录
  logout() {
    localStorage.removeItem(this.KEYS.LOGIN_USER);
    this.goToPage('index.html');
  },

  // 页面跳转
  goToPage(page) {
    window.location.href = page;
  },

  // ========== 核心新增：LLM大模型调用功能 ==========
  // 调用LLM生成旅游攻略
  async generateTravelStrategy(spotName) {
    // 1. 权限检查
    const auth = this.checkMemberAuth();
    if (!auth.hasAuth) {
      return { success: false, msg: auth.msg };
    }

    try {
      // 2. 获取智能体的prompt（优先用配置的，没有则用默认）
      const agents = this.getAgents();
      const agentPrompt = agents.length > 0 ? agents[0].prompt : this.LLM_CONFIG.DEFAULT_PROMPT;
      // 拼接知识库内容，让AI更精准
      const agentKnowledge = agents.length > 0 ? agents[0].knowledge : '';
      const finalPrompt = `${agentPrompt}\n补充知识库：${agentKnowledge}\n请基于以上信息，生成${spotName}的旅游攻略。`;

      // 3. 调用LLM接口
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), this.LLM_CONFIG.TIMEOUT);

      const response = await fetch(this.LLM_CONFIG.API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${auth.user.token || 'default-token'}` // 可选：如果后端需要token
        },
        body: JSON.stringify({
          prompt: finalPrompt, // 系统提示词（含知识库）
          question: `请生成${spotName}的详细旅游攻略`, // 用户问题
          temperature: 0.7 // 生成随机性，0-1之间
        }),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      // 4. 处理响应
      if (!response.ok) {
        throw new Error(`接口请求失败：${response.status}`);
      }

      const result = await response.json();
      // 兼容常见的后端返回格式
      if (result.code === 200 || result.success) {
        return {
          success: true,
          data: result.data || result.content || result.answer // 兼容不同的字段名
        };
      } else {
        throw new Error(result.msg || '生成攻略失败');
      }

    } catch (error) {
      console.error('LLM调用失败：', error);
      // 降级方案：使用本地模拟数据生成简单攻略
      return {
        success: false,
        msg: 'AI服务暂时不可用，为您展示基础攻略',
        data: this.generateFallbackStrategy(spotName)
      };
    }
  },

  // 降级方案：本地生成基础攻略（无LLM时使用）
  generateFallbackStrategy(spotName) {
    const spot = this.getSpots().find(s => s.name === spotName);
    const city = spot ? spot.city : '';
    const food = this.getFoodByCity(city);
    const path = this.getPaths().find(p => p.spotName === spotName)?.content || '暂无详细路线';

    return `
      <h4 class="font-bold text-lg mb-2">📌 ${spotName} 旅游攻略</h4>
      <div class="mb-3">
        <p class="font-medium">📍 所在城市：${city || '未知'}</p>
        <p class="font-medium">📝 景点介绍：${spot?.desc || '暂无介绍'}</p>
      </div>
      <div class="mb-3">
        <p class="font-medium">🗺️ 推荐路线：</p>
        <p>${path}</p>
      </div>
      <div class="mb-3">
        <p class="font-medium">🍜 当地美食：</p>
        <p>${food}</p>
      </div>
      <div class="text-gray-500 text-sm">
        <p>💡 提示：AI服务暂不可用，以上为基础攻略，登录会员可获取AI生成的详细攻略</p>
      </div>
    `;
  },

  // ========== 管理员专用：用户管理 ==========
  // 获取所有用户
  getAllUsers() {
    return JSON.parse(localStorage.getItem(this.KEYS.USERS) || '[]');
  },

  // 重置用户密码（默认123456）
  resetUserPassword(userId) {
    const users = this.getAllUsers();
    const index = users.findIndex(u => u.id === userId);
    if (index === -1) return false;
    users[index].password = '123456';
    localStorage.setItem(this.KEYS.USERS, JSON.stringify(users));
    return true;
  },

  // 封禁/解封用户
  toggleUserStatus(userId, status) {
    const users = this.getAllUsers();
    const index = users.findIndex(u => u.id === userId);
    if (index === -1) return false;
    users[index].status = status; // 'normal' 解封 / 'banned' 封禁
    localStorage.setItem(this.KEYS.USERS, JSON.stringify(users));
    return true;
  },

  // ========== 管理员专用：智能体/知识库管理 ==========
  // 获取所有智能体/知识库
  getAgents() {
    return JSON.parse(localStorage.getItem(this.KEYS.AGENTS) || '[]');
  },

  // 新增/编辑智能体
  saveAgent(agent) {
    const agents = this.getAgents();
    if (agent.id) {
      // 编辑
      const index = agents.findIndex(a => a.id === agent.id);
      if (index !== -1) agents[index] = agent;
    } else {
      // 新增
      agent.id = agents.length > 0 ? Math.max(...agents.map(a => a.id)) + 1 : 1;
      agents.push(agent);
    }
    localStorage.setItem(this.KEYS.AGENTS, JSON.stringify(agents));
    return true;
  },

  // 删除智能体
  deleteAgent(agentId) {
    let agents = this.getAgents();
    agents = agents.filter(a => a.id !== agentId);
    localStorage.setItem(this.KEYS.AGENTS, JSON.stringify(agents));
    return true;
  },

  // ========== 通用数据操作（保留之前的景点/美食/路径方法） ==========
  getSpots() {
    return JSON.parse(localStorage.getItem(this.KEYS.SPOTS) || '[]');
  },
  getFoods() {
    return JSON.parse(localStorage.getItem(this.KEYS.FOODS) || '[]');
  },
  getPaths() {
    return JSON.parse(localStorage.getItem(this.KEYS.PATHS) || '[]');
  },
  getFoodByCity(city) {
    const foods = this.getFoods();
    const food = foods.find(f => f.city === city);
    return food ? food.foods : '暂无美食推荐';
  },
  getPathBySpotId(spotId) {
    const paths = this.getPaths();
    const path = paths.find(p => p.id === spotId);
    return path ? path.content : '暂无路径规划';
  },
  saveSpot(spot) { /* 保留之前的实现 */
    const spots = this.getSpots();
    if (spot.id) {
      const index = spots.findIndex(s => s.id === spot.id);
      if (index !== -1) spots[index] = spot;
    } else {
      spot.id = spots.length > 0 ? Math.max(...spots.map(s => s.id)) + 1 : 1;
      spots.push(spot);
    }
    localStorage.setItem(this.KEYS.SPOTS, JSON.stringify(spots));
    return true;
  },
  deleteSpot(spotId) { /* 保留之前的实现 */
    let spots = this.getSpots();
    spots = spots.filter(s => s.id !== spotId);
    localStorage.setItem(this.KEYS.SPOTS, JSON.stringify(spots));
    return true;
  }
};

// 页面加载时初始化默认数据
Common.initDefaultData();