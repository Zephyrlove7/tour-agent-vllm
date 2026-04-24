-- 福州景点信息总表
CREATE TABLE IF NOT EXISTS `fuzhou_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='福州核心景点信息总表';

INSERT INTO `fuzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('三坊七巷', 'San Fang Qi Xiang', '福州市鼓楼区南后街', '鼓楼区', '全天开放', 0.00, '免费历史街区', '文化古街', '地铁1号线东街口站', '明清古建筑群，名人故居云集，闽文化发源地。【周边推荐美食】肉燕、鱼丸、佛跳墙、锅边糊。'),
('鼓山', 'Gu Shan', '福州市晋安区鼓山镇', '晋安区', '06:00-18:00', 0.00, '免费，涌泉寺另收费', '山岳景区', '公交7路/36路鼓山站', '福州第一名山，摩崖石刻，涌泉寺历史悠久。【周边推荐美食】素面、橄榄、闽菜。'),
('西湖公园', 'Xihu Gongyuan', '福州市鼓楼区湖滨路', '鼓楼区', '05:30-22:30', 0.00, '免费古典园林', '城市公园', '地铁1号线屏山站', '福建最古老园林，亭台楼阁，荷花盛开。【周边推荐美食】鱼丸、肉燕、芋泥。'),
('烟台山公园', 'Yantai Shan Gongyuan', '福州市仓山区烟台山', '仓山区', '全天开放', 0.00, '免费欧式建筑', '历史街区', '公交83路烟台山站', '近代领事馆建筑群，江景视野绝佳。【周边推荐美食】闽菜、甜品、咖啡、小吃。'),
('闽江夜游', 'Minjiang Yeyou', '福州市台江区江滨码头', '台江区', '19:00-21:00', 100.00, '游船票', '夜景观光', '台江码头乘船', '闽江灯光秀，城市夜景绝美。【周边推荐美食】海鲜、闽菜、锅边糊。');