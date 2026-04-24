-- 西安景点信息总表
CREATE TABLE IF NOT EXISTS `xian_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='西安景点信息总表';

INSERT INTO `xian_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('兵马俑', 'Bingmayong', '西安市临潼区秦陵北路', '临潼区', '08:30-17:30', 120.00, '需预约，世界文化遗产', '历史遗址', '地铁9号线华清池站换乘公交', '世界第八大奇迹，秦始皇陵陪葬坑，气势恢宏，震撼全球。【周边推荐美食】临潼石榴、肉夹馍、凉皮、油泼面、泡馍。'),
('西安城墙', 'Xian Chengqiang', '西安市中心环城路', '碑林区', '08:00-22:00', 54.00, '可骑行', '历史古迹', '地铁2号线永宁门站', '中国现存最完整古城墙，可骑行俯瞰西安全景。【周边推荐美食】回民街泡馍、肉夹馍、红柳烤肉、镜糕、酸梅汤。'),
('大唐不夜城', 'Datang Buyecheng', '西安市雁塔区慈恩路', '雁塔区', '全天开放，灯光18:00-23:00', 0.00, '免费', '文化街区', '地铁3/4号线大雁塔站', '盛唐文化夜景街区，灯光绝美，表演丰富，网红打卡地。【周边推荐美食】陕菜、葫芦鸡、柿子饼、桂花糕。'),
('大雁塔', 'Dayanta', '西安市雁塔区慈恩寺内', '雁塔区', '08:30-17:30', 40.00, '登塔另收费', '古建筑', '地铁3/4号线大雁塔站', '唐代佛教圣地，玄奘藏经之处，西安标志建筑。【周边推荐美食】凉皮、肉夹馍、油茶麻花、甑糕。'),
('回民街', 'Huimin Street', '西安市莲湖区北院门', '莲湖区', '全天开放', 0.00, '免费', '美食街区', '地铁2号线钟楼站', '西安最著名美食街，清真小吃云集。【周边推荐美食】泡馍、烤肉、镜糕、红柳烤肉、贾三灌汤包。');