-- 大理景点信息总表
CREATE TABLE IF NOT EXISTS `dali_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='大理景点信息表';

-- 大理景点示例数据
INSERT INTO `dali_scenic_spots` (`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `intro`, `score`) VALUES
('大理古城', 'dali gucheng', '大理镇', '大理市', '全天开放', 0.00, '国家级历史文化名城，保留明清风貌，白族建筑、石板路、洋人街充满文艺气息', 4.6),
('洱海', 'erhai', '大理市洱海流域', '大理市', '全天开放', 0.00, '云南第二大淡水湖，环湖骑行、乘船游湖，欣赏“苍山雪、洱海月”美景', 4.8),
('苍山', 'cangshan', '大理市西郊', '大理市', '08:30-16:10（索道运营时间）', 110.00, '大理“风花雪月”之一，徒步、索道登山，俯瞰洱海全景，观赏高山杜鹃', 4.7),
('双廊古镇', 'shuanglang guzhen', '双廊镇', '大理市', '全天开放', 0.00, '洱海东北岸古镇，被誉为“洱海风光第一镇”，适合发呆、看海、拍照', 4.6),
('崇圣寺三塔', 'chongsheng si sant a', '大理镇三文笔村', '大理市', '07:20-18:30', 75.00, '大理标志性建筑，始建于南诏时期，佛塔与苍山洱海相映成趣，历史底蕴深厚', 4.7),
('喜洲古镇', 'xizhou guzhen', '喜洲镇', '大理市', '全天开放', 0.00, '白族聚居古镇，保存完整的白族民居建筑群，品尝喜洲粑粑，感受白族民俗', 4.5),
('沙溪古镇', 'shaxi guzhen', '沙溪镇', '剑川县', '全天开放', 0.00, '茶马古道上的千年古镇，古朴宁静，适合慢游，体验原生态白族生活', 4.8);