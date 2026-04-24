-- 杭州景点信息总表
CREATE TABLE IF NOT EXISTS `hangzhou_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式',
    `description` TEXT COMMENT '景点简介（含周边美食）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='杭州景点信息总表';

INSERT INTO `hangzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('西湖', 'Xihu', '杭州市西湖区西湖风景区', '西湖区', '全天开放', 0.00, '免费，世界文化遗产', '自然景观', '地铁1号线龙翔桥站', '人间天堂，杭州象征，三潭印月、断桥、苏堤闻名天下。【周边推荐美食】西湖醋鱼、龙井虾仁、东坡肉、藕粉、定胜糕。'),
('灵隐寺', 'Lingyinsi', '杭州市西湖区灵隐路法云弄1号', '西湖区', '06:30-17:30', 75.00, '含飞来峰门票', '佛教古寺', '公交灵隐站', '中国最早佛教寺院之一，香火极旺，环境清幽。【周边推荐美食】素面、龙井茶糕、佛家素食、西湖藕粉。'),
('雷峰塔', 'Leifengta', '杭州市西湖区南山路15号', '西湖区', '08:00-17:30', 40.00, '登塔看西湖全景', '古建筑', '公交净寺站', '西湖地标，白蛇传传说地，登塔俯瞰西湖绝美。【周边推荐美食】西湖醋鱼、东坡肉、小笼包、茶点。'),
('河坊街', 'Hefangjie', '杭州市上城区河坊街', '上城区', '全天开放', 0.00, '免费', '古街街区', '地铁1号线定安路站', '南宋古街，老字号、小吃、手工艺品云集。【周边推荐美食】葱包烩、定胜糕、藕粉、杭帮菜。'),
('西溪湿地', 'Xixi Shidi', '杭州市西湖区西溪路', '西湖区', '08:00-17:30', 80.00, '湿地公园', '自然生态', '地铁3号线西溪湿地南站', '城市次生湿地，水乡风光，生态绝佳，慢生活胜地。【周边推荐美食】船菜、湖鲜、茶点、江南小吃。');