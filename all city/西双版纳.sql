-- 西双版纳景点信息总表
CREATE TABLE IF NOT EXISTS `xishuangbanna_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='西双版纳景点信息表';

-- 西双版纳景点示例数据
INSERT INTO `xishuangbanna_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('中科院西双版纳热带植物园', 'zhongkeyuan xishuangbanna redai zhiwuyuan', '勐腊县勐仑镇', '勐腊县', '08:00-18:00', 80.00, '中国最大的热带植物园，收集上万种热带植物，王莲、绞杀榕是特色', 4.8),
('曼听公园', 'manting gongyuan', '景洪市曼听路35号', '景洪市', '08:00-21:30', 40.00, '傣王御花园，融合热带园林与傣族文化，夜晚有篝火晚会和傣秀表演', 4.7),
('野象谷', 'yexiang gu', '景洪市勐养镇', '景洪市', '08:00-18:00', 60.00, '中国唯一能近距离观测野生亚洲象的景区，可乘雨林索道、喂大象', 4.6),
('告庄西双景', 'gaozhuang xishuangjing', '景洪市沧江新区', '景洪市', '全天开放', 0.00, '复刻傣泰风貌的文旅小镇，星光夜市是核心，适合吃傣味、拍傣装写真', 4.7),
('望天树景区', 'wangtianshu jingqu', '勐腊县补蚌村', '勐腊县', '08:30-18:00', 75.00, '热带雨林核心区，可走36米高的空中走廊，俯瞰雨林全貌', 4.7),
('傣族园', 'daizu yuan', '景洪市橄榄坝', '景洪市', '08:00-18:00', 45.00, '由5个傣族村寨组成，可体验泼水节、住傣家竹楼、吃手抓饭', 4.6);