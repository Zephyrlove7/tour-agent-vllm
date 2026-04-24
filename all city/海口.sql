-- 海口景点信息总表
CREATE TABLE IF NOT EXISTS `haikou_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='海口景点信息表';

-- 海口景点示例数据
INSERT INTO `haikou_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('骑楼老街', 'qilou laojie', '龙华区中山路', '龙华区', '全天开放', 0.00, '海口骑楼建筑历史文化街区，南洋风格骑楼建筑群，感受百年商埠风情', 4.7),
('万绿园', 'wanlvyuan', '龙华区滨海大道', '龙华区', '06:00-23:00', 0.00, '大型城市热带海滨公园，适合休闲散步、亲子游玩，俯瞰海口湾', 4.6),
('假日海滩', 'jiari haitan', '秀英区滨海大道', '秀英区', '全天开放', 0.00, '海口热门滨海沙滩，可游泳、看日落，周边有温泉、烧烤等配套', 4.5),
('火山口地质公园', 'huoshan kou dizhi gongyuan', '秀英区石山镇', '秀英区', '08:00-18:00', 54.00, '中国为数不多的全新世火山地貌景区，观赏火山口、熔岩隧道，了解火山文化', 4.6),
('五公祠', 'wugong ci', '琼山区海府路', '琼山区', '08:00-17:30', 17.00, '海南历史文化地标，纪念唐宋五位被贬名臣，古建筑群与园林结合', 4.4),
('海口钟楼', 'haikou zhonglou', '美兰区长堤路', '美兰区', '全天开放（外观）', 0.00, '海口标志性建筑，见证城市发展，适合拍照打卡，周边是骑楼老街片区', 4.5),
('东寨港红树林', 'dongzhaigang hongshulin', '美兰区演丰镇', '美兰区', '08:00-18:00', 45.00, '中国最大的红树林自然保护区，乘船观赏“海上森林”，观鸟、科普皆宜', 4.6);