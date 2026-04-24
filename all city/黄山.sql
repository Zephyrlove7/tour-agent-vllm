-- 黄山景点信息总表
CREATE TABLE IF NOT EXISTS `huangshan_scenic_spots` (
  `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）',
  `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
  `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音',
  `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
  `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
  `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
  `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格（0为免费）',
  `intro` TEXT COMMENT '景点介绍',
  `cover_img` VARCHAR(255) DEFAULT '' COMMENT '封面图片链接',
  `score` DECIMAL(2,1) DEFAULT 0.0 COMMENT '用户评分（0-5.0）',
  `status` TINYINT DEFAULT 1 COMMENT '状态：1上架 0下架',
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_spot_name` (`spot_name`),
  KEY `idx_district` (`district`),
  KEY `idx_score` (`score`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='黄山景点信息表';

-- 黄山景点示例数据
INSERT INTO `huangshan_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('黄山风景区', 'huangshan fengjingqu', '黄山区汤口镇', '黄山区', '06:30-17:00（旺季）；07:00-16:30（淡季）', 190.00, '“天下第一奇山”，以奇松、怪石、云海、温泉、冬雪“五绝”闻名，迎客松是标志', 4.9),
('宏村', 'hongcun', '黟县宏村镇', '黟县', '07:30-17:30', 104.00, '“中国画里的乡村”，徽派古村代表，月沼、南湖是核心景观，适合写生、拍照', 4.8),
('西递', 'xidi', '黟县西递镇', '黟县', '07:30-17:30', 104.00, '徽派古村，保留完整的明清民居，牌坊、祠堂、宅院彰显徽商文化', 4.7),
('屯溪老街', 'tunxi laojie', '屯溪区老街街道', '屯溪区', '全天开放', 0.00, '“流动的清明上河图”，徽派建筑商业街，吃徽菜、买徽墨歙砚、黄山毛峰', 4.6),
('黄山翡翠谷', 'huangshan feicuigu', '黄山区汤口镇', '黄山区', '08:00-17:00', 60.00, '“情人谷”，以彩池、瀑布、竹林为特色，《卧虎藏龙》取景地', 4.6),
('呈坎古镇', 'chengkan guzhen', '徽州区呈坎镇', '徽州区', '07:30-17:30', 80.00, '“中国风水第一村”，八卦布局的古村，保留宋代建筑，文化底蕴深厚', 4.7);