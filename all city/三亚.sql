-- 三亚景点信息总表
CREATE TABLE IF NOT EXISTS `sanya_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='三亚景点信息表';

-- 三亚景点示例数据
INSERT INTO `sanya_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('亚龙湾热带天堂森林公园', 'yalongwan redai tiantang senlin gongyuan', '吉阳区亚龙湾国家旅游度假区', '吉阳区', '07:30-18:00', 145.00, '《非诚勿扰2》取景地，热带雨林景观，俯瞰亚龙湾全景，体验高空滑索、玻璃栈道', 4.6),
('蜈支洲岛', 'wuzhizhou dao', '海棠区蜈支洲岛', '海棠区', '08:00-17:30（上岛截止16:00）', 136.00, '三亚热门海岛，水清沙白，适合潜水、摩托艇等水上项目，被誉为“中国马尔代夫”', 4.7),
('天涯海角', 'tianya haijiao', '天涯区马岭山脚下', '天涯区', '07:30-18:30', 68.00, '三亚标志性景区，以“天涯”“海角”石刻闻名，感受滨海浪漫风情', 4.4),
('南山文化旅游区', 'nanshan wenhua luyouqu', '崖州区南山村', '崖州区', '08:00-17:00', 108.00, '以佛教文化为核心，拥有108米海上观音像，祈福、观赏佛教艺术', 4.7),
('三亚湾椰梦长廊', 'sanya wan yemeng changlang', '天涯区三亚湾滨海大道', '天涯区', '全天开放', 0.00, '18公里滨海椰林带，适合看日落、骑行、散步，是三亚城市名片', 4.5),
('大东海', 'dadonghai', '吉阳区榆亚大道', '吉阳区', '全天开放', 0.00, '老牌滨海沙滩，海水清澈，适合游泳、沙滩休闲，周边餐饮配套成熟', 4.3),
('鹿回头风景区', 'luhuitou fengjingqu', '吉阳区鹿岭路', '吉阳区', '07:30-22:00', 38.00, '登高俯瞰三亚全景与三亚湾，传说黎族爱情故事，夜景极佳', 4.6);