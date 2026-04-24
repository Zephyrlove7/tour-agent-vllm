-- 张家界景点信息总表
CREATE TABLE IF NOT EXISTS `zhangjiajie_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='张家界景点信息表';

-- 张家界景点示例数据
INSERT INTO `zhangjiajie_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('张家界国家森林公园', 'zhangjiajie guojia senlin gongyuan', '武陵源区金鞭路', '武陵源区', '07:30-18:00（旺季）；08:00-17:30（淡季）', 225.00, '《阿凡达》“哈利路亚山”取景地，含黄石寨、袁家界、天子山等核心景区，奇峰三千、秀水八百', 4.9),
('天门山国家森林公园', 'tianmenshan guojia senlin gongyuan', '永定区大庸中路', '永定区', '08:00-18:00', 278.00, '以天门洞、99道弯盘山公路、玻璃栈道闻名，乘高山索道俯瞰全城', 4.8),
('黄龙洞', 'huanglong dong', '武陵源区索溪峪镇', '武陵源区', '08:00-17:30', 100.00, '“中华第一洞”，溶洞内有地下河、龙宫大厅，乘船游览如入仙境', 4.7),
('张家界大峡谷', 'zhangjiajie daxia gu', '慈利县三官寺乡', '慈利县', '08:00-17:00', 118.00, '以峡谷风光、玻璃桥为核心，玻璃桥是世界最高最长的玻璃人行桥', 4.7),
('凤凰古城', 'fenghuang gucheng', '凤凰县沱江镇', '凤凰县', '全天开放（核心景区门票148元）', 0.00, '湘西千年古城，沱江泛舟、吊脚楼、古城墙，夜景绝美', 4.8),
('百龙天梯', 'bailong tianti', '武陵源区袁家界', '武陵源区', '07:30-18:00', 72.00, '依附悬崖修建的户外电梯，66秒直达袁家界，俯瞰神兵聚会峰林', 4.6);