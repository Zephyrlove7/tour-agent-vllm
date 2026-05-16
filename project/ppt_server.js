/**
 * 红色教案PPT生成服务器
 * 启动：node ppt_server.js
 * 接口：POST /generate-ppt
 */
const express = require('express');
const PptxGenJS = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

const app = express();
app.use(express.json({ limit: '10mb' }));

// CORS - 允许前端跨域访问
app.use((req, res, next) => {
    res.header('Access-Control-Allow-Origin', '*');
    res.header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.header('Access-Control-Allow-Headers', 'Content-Type');
    if (req.method === 'OPTIONS') {
        return res.sendStatus(200);
    }
    next();
});

// 红色景点数据（直接从 red-map.html 中提取的简化版）
const SPOTS_DATA = {
  "1": { name: '宁波樟村四明山革命烈士陵园', district: '海曙区', category: '烈士纪念设施' },
  "2": { name: '浙东（四明山）抗日根据地旧址群', district: '余姚市', category: '革命旧址' },
  "3": { name: '浙东革命根据地纪念馆', district: '余姚市', category: '纪念馆' },
  "4": { name: '镇海口海防历史纪念馆', district: '镇海区', category: '历史纪念馆' },
  "5": { name: '柔石故居', district: '宁海县', category: '名人故居' },
  "6": { name: '殷夫故居', district: '象山县', category: '名人故居' },
  "7": { name: '杨贤江故居', district: '慈溪市', category: '名人故居' },
  "8": { name: '卓兰芳烈士纪念馆', district: '奉化区', category: '烈士纪念馆' },
  "9": { name: '宁波博物院', district: '鄞州区', category: '综合博物馆' },
  "10": { name: '宁波帮博物馆', district: '镇海区', category: '专题博物馆' }
};

// 根据景点信息生成教案PPT
async function generateLessonPPT(spotId) {
  const spot = SPOTS_DATA[spotId];
  if (!spot) throw new Error(`景点不存在: ${spotId}`);

  const pptx = new PptxGenJS();
  
  // ========== 全局设计主题 ==========
  pptx.author = '宁波红色地图';
  pptx.title = `${spot.name} - 红色课堂教案`;
  pptx.subject = '红色教育';
  pptx.layout = 'LAYOUT_WIDE'; // 16:9

  // 主题色
  const RED = 'C41E3A';
  const DARK_RED = '7F1D1D';
  const GOLD = 'D4A017';
  const WHITE = 'FFFFFF';
  const CREAM = 'FFF5F5';
  const DARK = '1F2937';
  const GRAY = '6B7280';

  // 辅助函数
  function addSlideNumber(slide, num, total) {
    slide.addText(`${num} / ${total}`, {
      x: 8.5, y: 5.3, w: 1.5, h: 0.4,
      fontSize: 9, color: GRAY, align: 'right',
      fontFace: 'Microsoft YaHei'
    });
  }

  function addBottomLine(slide) {
    slide.addShape(pptx.ShapeType.line, {
      x: 0.5, y: 5.15, w: 9, h: 0,
      line: { color: RED, width: 1.5 }
    });
  }

  // 总页数
  const TOTAL_SLIDES = 9;

  // ========== 第1页：封面 ==========
  let slide = pptx.addSlide();
  // 深红色背景
  slide.background = { fill: DARK_RED };
  // 装饰线
  slide.addShape(pptx.ShapeType.rect, {
    x: 0, y: 0, w: 10, h: 0.08, fill: { color: GOLD }
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0, y: 5.6, w: 10, h: 0.08, fill: { color: GOLD }
  });
  // 五角星装饰
  slide.addText('★', {
    x: 4.5, y: 0.8, w: 1, h: 0.8,
    fontSize: 48, color: GOLD, align: 'center',
    fontFace: 'Microsoft YaHei'
  });
  // 标题
  slide.addText(spot.name, {
    x: 1, y: 1.8, w: 8, h: 1.2,
    fontSize: 32, color: WHITE, bold: true, align: 'center',
    fontFace: 'Microsoft YaHei'
  });
  // 副标题
  slide.addText('红色教育课堂教案', {
    x: 2, y: 3.0, w: 6, h: 0.6,
    fontSize: 20, color: GOLD, align: 'center',
    fontFace: 'Microsoft YaHei'
  });
  // 信息
  slide.addText(`${spot.district} · ${spot.category}`, {
    x: 2, y: 3.7, w: 6, h: 0.5,
    fontSize: 14, color: 'FCA5A5', align: 'center',
    fontFace: 'Microsoft YaHei'
  });
  slide.addText('适用于：中小学红色教育 / 思政课 / 主题班会', {
    x: 1.5, y: 4.3, w: 7, h: 0.5,
    fontSize: 12, color: 'FCA5A5', align: 'center',
    fontFace: 'Microsoft YaHei'
  });
  addSlideNumber(slide, 1, TOTAL_SLIDES);

  // ========== 第2页：教学目标 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  // 标题
  slide.addText('一、教学目标', {
    x: 0.5, y: 0.3, w: 5, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  const objectives = [
    { label: '知识与认知', icon: '📖', text: `了解${spot.name}的历史背景、革命意义及其在浙东革命史上的地位` },
    { label: '情感与态度', icon: '❤️', text: '培养学生的爱国主义情感，感悟革命先烈的崇高精神和坚定信念' },
    { label: '能力与方法', icon: '🔍', text: '学会通过实地参观、史料分析等方式进行红色文化探究学习' }
  ];

  objectives.forEach((obj, i) => {
    const y = 1.3 + i * 1.3;
    slide.addShape(pptx.ShapeType.roundRect, {
      x: 0.5, y, w: 9, h: 1.1,
      fill: { color: i === 0 ? 'FEF2F2' : i === 1 ? 'FFF7ED' : 'F0FDF4' },
      rectRadius: 0.1,
      line: { color: i === 0 ? 'FCA5A5' : i === 1 ? 'FDBA74' : '86EFAC', width: 1 }
    });
    slide.addText(`${obj.icon}  ${obj.label}`, {
      x: 0.8, y: y + 0.08, w: 8, h: 0.4,
      fontSize: 15, color: DARK, bold: true, fontFace: 'Microsoft YaHei'
    });
    slide.addText(obj.text, {
      x: 0.8, y: y + 0.5, w: 8.4, h: 0.5,
      fontSize: 12, color: GRAY, fontFace: 'Microsoft YaHei'
    });
  });
  addSlideNumber(slide, 2, TOTAL_SLIDES);

  // ========== 第3页：教学重点与难点 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('二、教学重点与难点', {
    x: 0.5, y: 0.3, w: 6, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  // 重点
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 1.3, w: 9, h: 1.6,
    fill: { color: 'FFF1F2' }, rectRadius: 0.1
  });
  slide.addText('🔴  教学重点', {
    x: 0.8, y: 1.4, w: 8, h: 0.5,
    fontSize: 18, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText('了解景点的红色历史背景和革命先烈的英雄事迹；理解该景点在浙东革命历史中的重要地位和意义', {
    x: 0.8, y: 2.0, w: 8.4, h: 0.7,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei'
  });

  // 难点
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 3.2, w: 9, h: 1.6,
    fill: { color: 'FFF7ED' }, rectRadius: 0.1
  });
  slide.addText('🟡  教学难点', {
    x: 0.8, y: 3.3, w: 8, h: 0.5,
    fontSize: 18, color: 'D97706', bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText('引导学生将历史事件与当代价值联系起来，理解红色精神的时代意义；培养学生的历史思辨能力和家国情怀', {
    x: 0.8, y: 3.9, w: 8.4, h: 0.7,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei'
  });

  addSlideNumber(slide, 3, TOTAL_SLIDES);

  // ========== 第4页：教学准备 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('三、教学准备', {
    x: 0.5, y: 0.3, w: 6, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  const preparations = [
    { title: '教师准备', items: ['收集景点相关历史资料、图片和视频', '准备多媒体课件（本PPT）', '提前联系景点预约参观（如实地教学）', '设计学习任务单和评价量表'] },
    { title: '学生准备', items: ['预习景点相关历史背景知识', '准备笔记本和相机（记录参观要点）', '分组并明确各组任务', '提前阅读推荐书目或文章'] }
  ];

  preparations.forEach((prep, i) => {
    const x = 0.5 + i * 4.7;
    slide.addShape(pptx.ShapeType.roundRect, {
      x, y: 1.3, w: 4.3, h: 3.5,
      fill: { color: i === 0 ? 'FEF2F2' : 'F5F3FF' },
      rectRadius: 0.1
    });
    slide.addText(prep.title, {
      x: x + 0.3, y: 1.5, w: 3.7, h: 0.5,
      fontSize: 16, color: RED, bold: true, fontFace: 'Microsoft YaHei'
    });
    prep.items.forEach((item, j) => {
      slide.addText(`•  ${item}`, {
        x: x + 0.3, y: 2.1 + j * 0.6, w: 3.7, h: 0.5,
        fontSize: 11, color: DARK, fontFace: 'Microsoft YaHei'
      });
    });
  });
  addSlideNumber(slide, 4, TOTAL_SLIDES);

  // ========== 第5页：教学过程（一）导入 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('四、教学过程', {
    x: 0.5, y: 0.3, w: 5, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  // 步骤1：导入
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 1.3, w: 9, h: 1.6,
    fill: { color: 'FEF2F2' }, rectRadius: 0.1
  });
  slide.addText('环节一：情境导入（5分钟）', {
    x: 0.8, y: 1.4, w: 8, h: 0.5,
    fontSize: 18, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText([
    '① 展示景点历史照片，提问："你知道这里发生过什么故事吗？"',
    '② 播放1-2分钟景点短视频，激发学生兴趣',
    '③ 引出课题：今天我们一起来了解身边的红色历史'
  ].join('\n'), {
    x: 0.8, y: 2.0, w: 8.4, h: 0.8,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei',
    lineSpacing: 22
  });

  // 步骤2：讲授
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 3.2, w: 9, h: 1.8,
    fill: { color: 'FFF7ED' }, rectRadius: 0.1
  });
  slide.addText('环节二：新知讲授（15分钟）', {
    x: 0.8, y: 3.3, w: 8, h: 0.5,
    fontSize: 18, color: 'D97706', bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText([
    '① 按时间线讲解景点的历史背景和重要事件',
    '② 介绍与此景点相关的革命英雄人物及其事迹',
    '③ 展示历史文物/文献图片，增强历史真实感'
  ].join('\n'), {
    x: 0.8, y: 3.9, w: 8.4, h: 0.9,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei',
    lineSpacing: 22
  });
  addSlideNumber(slide, 5, TOTAL_SLIDES);

  // ========== 第6页：教学过程（二）探究 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('四、教学过程（续）', {
    x: 0.5, y: 0.3, w: 6, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  // 3. 小组探究
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 1.3, w: 9, h: 1.6,
    fill: { color: 'F0FDF4' }, rectRadius: 0.1
  });
  slide.addText('环节三：小组探究（10-15分钟）', {
    x: 0.8, y: 1.4, w: 8, h: 0.5,
    fontSize: 18, color: '059669', bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText([
    '① 分组讨论：每个小组围绕一个思考题展开讨论',
    '② 角色扮演：学生分角色模拟历史场景或对话',
    '③ 成果分享：各小组选派代表分享讨论成果'
  ].join('\n'), {
    x: 0.8, y: 2.0, w: 8.4, h: 0.8,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei',
    lineSpacing: 22
  });

  // 4. 总结升华
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 3.2, w: 9, h: 1.8,
    fill: { color: 'F5F3FF' }, rectRadius: 0.1
  });
  slide.addText('环节四：总结升华（5分钟）', {
    x: 0.8, y: 3.3, w: 8, h: 0.5,
    fontSize: 18, color: '7C3AED', bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addText([
    '① 教师总结本课核心知识点和情感主线',
    '② 引导学生思考："革命精神在今天有什么意义？"',
    '③ 全体齐读一段革命诗词或名言，升华情感'
  ].join('\n'), {
    x: 0.8, y: 3.9, w: 8.4, h: 0.9,
    fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei',
    lineSpacing: 22
  });
  addSlideNumber(slide, 6, TOTAL_SLIDES);

  // ========== 第7页：互动讨论题 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('五、课堂讨论题', {
    x: 0.5, y: 0.3, w: 6, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  const discussions = [
    '革命先辈们在艰苦的条件下为什么能够坚持斗争？',
    `${spot.name}承载了怎样的红色记忆？它对我们今天有什么启示？`,
    '作为新时代青少年，我们应该如何传承和弘扬革命精神？',
    `如果有机会为${spot.name}设计一个参观路线，你会怎么安排？`
  ];

  discussions.forEach((q, i) => {
    const y = 1.3 + i * 1.0;
    slide.addText(`Q${i + 1}`, {
      x: 0.5, y, w: 0.6, h: 0.5,
      fontSize: 14, color: WHITE, bold: true, align: 'center', fontFace: 'Microsoft YaHei',
      fill: { color: RED }, rectRadius: 0.06
    });
    slide.addText(q, {
      x: 1.3, y, w: 8, h: 0.6,
      fontSize: 13, color: DARK, fontFace: 'Microsoft YaHei',
      valign: 'middle'
    });
    if (i < 3) {
      slide.addShape(pptx.ShapeType.line, {
        x: 1.3, y: y + 0.75, w: 8, h: 0,
        line: { color: 'FEE2E2', width: 0.5 }
      });
    }
  });
  addSlideNumber(slide, 7, TOTAL_SLIDES);

  // ========== 第8页：课后作业 ==========
  slide = pptx.addSlide();
  slide.background = { fill: WHITE };
  addBottomLine(slide);
  slide.addText('六、课后作业', {
    x: 0.5, y: 0.3, w: 6, h: 0.7,
    fontSize: 28, color: RED, bold: true, fontFace: 'Microsoft YaHei'
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 0.95, w: 1.2, h: 0.06, fill: { color: RED }
  });

  const homework = [
    { title: '基础作业', type: '必做', icon: '📝', tasks: ['撰写一篇300-500字的参观感想或学习心得', '完成学习任务单上的全部题目'] },
    { title: '拓展作业', type: '选做', icon: '🌟', tasks: ['制作一份关于该景点的手抄报或电子小报', '采访家中长辈，收集家乡的红色故事并在班级分享', '绘制一张该景点的参观路线图并附文字说明'] }
  ];

  homework.forEach((hw, i) => {
    const x = 0.5 + i * 4.7;
    slide.addShape(pptx.ShapeType.roundRect, {
      x, y: 1.3, w: 4.3, h: 3.5,
      fill: { color: i === 0 ? 'FEF2F2' : 'FFF7ED' },
      rectRadius: 0.1
    });
    slide.addText(`${hw.icon}  ${hw.title}`, {
      x: x + 0.2, y: 1.4, w: 3.9, h: 0.5,
      fontSize: 16, color: RED, bold: true, fontFace: 'Microsoft YaHei'
    });
    slide.addShape(pptx.ShapeType.roundRect, {
      x: x + 0.2, y: 1.95, w: 0.8, h: 0.35,
      fill: { color: hw.type === '必做' ? RED : GOLD },
      rectRadius: 0.04
    });
    slide.addText(hw.type, {
      x: x + 0.2, y: 1.95, w: 0.8, h: 0.35,
      fontSize: 10, color: WHITE, align: 'center', fontFace: 'Microsoft YaHei'
    });
    hw.tasks.forEach((task, j) => {
      slide.addText(`${j + 1}. ${task}`, {
        x: x + 0.3, y: 2.5 + j * 0.65, w: 3.7, h: 0.6,
        fontSize: 11, color: DARK, fontFace: 'Microsoft YaHei'
      });
    });
  });
  addSlideNumber(slide, 8, TOTAL_SLIDES);

  // ========== 第9页：结语 ==========
  slide = pptx.addSlide();
  slide.background = { fill: DARK_RED };
  slide.addShape(pptx.ShapeType.rect, {
    x: 0, y: 0, w: 10, h: 0.08, fill: { color: GOLD }
  });
  slide.addShape(pptx.ShapeType.rect, {
    x: 0, y: 5.6, w: 10, h: 0.08, fill: { color: GOLD }
  });
  slide.addText('★  ★  ★', {
    x: 3, y: 1.0, w: 4, h: 0.8,
    fontSize: 36, color: GOLD, align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText('铭记历史  不忘初心', {
    x: 1.5, y: 2.0, w: 7, h: 1.0,
    fontSize: 36, color: WHITE, bold: true, align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText('传承红色基因  赓续精神血脉', {
    x: 1.5, y: 3.0, w: 7, h: 0.8,
    fontSize: 20, color: GOLD, align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText(`${spot.name}`, {
    x: 1.5, y: 3.8, w: 7, h: 0.5,
    fontSize: 14, color: 'FCA5A5', align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText('宁波红色地图 · 红色教育系列课程', {
    x: 2, y: 4.8, w: 6, h: 0.4,
    fontSize: 11, color: 'FCA5A5', align: 'center', fontFace: 'Microsoft YaHei'
  });
  addSlideNumber(slide, 9, TOTAL_SLIDES);

  // 生成PPT
  const buffer = await pptx.write({ outputType: 'nodebuffer' });
  return buffer;
}

// ========== API端点 ==========
app.post('/generate-ppt', async (req, res) => {
  try {
    const { spotId } = req.body;
    if (!spotId || !SPOTS_DATA[spotId]) {
      return res.status(400).json({ error: '无效的景点ID' });
    }
    
    const spot = SPOTS_DATA[spotId];
    const buffer = await generateLessonPPT(spotId);
    const filename = encodeURIComponent(`${spot.name}_红色课堂教案.pptx`);
    
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.presentationml.presentation');
    res.setHeader('Content-Disposition', `attachment; filename*=UTF-8''${filename}`);
    res.send(buffer);
    
    console.log(`[PPT生成成功] ${spot.name}`);
  } catch (error) {
    console.error('[PPT生成失败]', error);
    res.status(500).json({ error: 'PPT生成失败', message: error.message });
  }
});

// ========== 启动服务 ==========
const PORT = 3001;
app.listen(PORT, '127.0.0.1', () => {
  console.log(`📊 红色教案PPT生成服务已启动: http://127.0.0.1:${PORT}`);
  console.log(`   POST /generate-ppt  请求体示例: {"spotId": "1"}`);
  console.log(`   可用景点ID: ${Object.keys(SPOTS_DATA).join(', ')}`);
});
