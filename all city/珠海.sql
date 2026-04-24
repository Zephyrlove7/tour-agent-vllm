-- 珠海景点信息总表
CREATE TABLE IF NOT EXISTS `zhuhai_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='珠海核心景点信息总表';

INSERT INTO `zhuhai_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('珠海长隆海洋王国', 'Changhai Haiyang Wangguo', '珠海市香洲区长隆大道', '香洲区', '10:00-21:00', 398.00, '亲子首选', '主题乐园', 'K10路公交直达', '全球顶级海洋乐园，海豚、白鲸、烟花秀。【周边推荐美食】海鲜、粤菜、椰子鸡、甜品。'),
('情侣路', 'Qinglv Lu', '珠海市香洲区情侣路', '香洲区', '全天开放', 0.00, '免费海岸线', '海滨公路', '公交9路/99路', '珠海城市名片，沿海骑行，看港珠澳大桥。【周边推荐美食】生蚝、海鲜、肠粉、早茶。'),
('圆明新园', 'Yuanming Xin Yuan', '珠海市香洲区兰埔路', '香洲区', '09:00-22:00', 0.00, '免费仿古建筑', '文化景区', '地铁1号线圆明新园站', '复刻圆明园景观，古风拍照。【周边推荐美食】粤菜、煲仔饭、糖水。'),
('港珠澳大桥', 'Gang Zhu Ao Daqiao', '珠海口岸至香港口岸', '香洲区', '全天', 0.00, '乘车观光', '现代工程', '珠海公路口岸', '世界最长跨海大桥，震撼壮观。【周边推荐美食】海鲜、粤式小吃。'),
('外伶仃岛', 'Wailingding Dao', '珠海市香洲区担杆镇', '香洲区', '全天', 0.00, '船票另购', '海岛', '香洲港码头乘船', '碧海蓝天，海鲜新鲜，安静度假。【周边推荐美食】海胆、石斑鱼、生蚝、海鲜粥。');