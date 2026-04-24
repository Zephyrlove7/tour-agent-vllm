-- 桂林景点信息总表
CREATE TABLE IF NOT EXISTS `guilin_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='桂林核心景点信息总表';

INSERT INTO `guilin_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('漓江', 'Li Jiang', '桂林市灵川县至阳朔县', '灵川县/阳朔县', '全天', 260.00, '游船票含行程', '自然山水', '磨盘山码头乘船', '桂林山水甲天下，百里画廊。【周边推荐美食】啤酒鱼、桂林米粉、田螺酿、荔浦芋扣肉。'),
('象鼻山', 'Xiangbi Shan', '桂林市象山区滨江路1号', '象山区', '07:00-18:00', 0.00, '免费', '自然地标', '公交2路象鼻山站', '桂林城徽，山形如大象饮水。【周边推荐美食】米粉、桂花糕、油茶。'),
('两江四湖', 'Liang Jiang Si Hu', '桂林市秀峰区滨江路', '秀峰区', '夜游19:00-21:30', 190.00, '船票夜游', '水景景区', '公交3路/11路', '环城水系，夜景灯光绝美。【周边推荐美食】桂林菜、油茶、米粉、糍粑。'),
('阳朔西街', 'Yangshuo Xijie', '桂林市阳朔县西街', '阳朔县', '全天开放', 0.00, '免费古街', '民俗街区', '阳朔汽车站步行', '中西融合老街，酒吧、小吃、民宿云集。【周边推荐美食】啤酒鱼、米粉、烤乳猪、桂花酒。'),
('龙脊梯田', 'Longji Titian', '桂林市龙胜县', '龙胜县', '全天', 100.00, '观光车另购', '田园景观', '桂林客运站大巴', '千年梯田，云雾缭绕，四季皆美。【周边推荐美食】竹筒饭、腊肉、油茶、农家菜。');