-- 深圳景点信息总表
CREATE TABLE IF NOT EXISTS `shenzhen_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='深圳核心景点信息总表';

INSERT INTO `shenzhen_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('世界之窗', 'Shijie Zhi Chuang', '深圳市南山区深南大道9037号', '南山区', '09:00-22:00', 220.00, '夜场票更便宜', '主题乐园', '地铁1号线世界之窗站', '微缩世界景观，各国地标一网打尽。【周边推荐美食】粤菜、椰子鸡、肠粉、茶点。'),
('深圳湾公园', 'Shenzhen Wan Gongyuan', '深圳市南山区滨海大道', '南山区', '全天开放', 0.00, '免费，骑行看海', '城市公园', '地铁9号线深圳湾公园站', '滨海绿道，看香港，观鸟散步胜地。【周边推荐美食】海鲜、潮汕菜、烧烤、奶茶。'),
('东门步行街', 'Dongmen Buxingjie', '深圳市罗湖区东门', '罗湖区', '全天开放', 0.00, '免费美食购物街', '商业街区', '地铁1号线老街站', '深圳最老牌商圈，小吃超多，平价好物。【周边推荐美食】章鱼小丸子、烤冷面、酸辣粉、糖水。'),
('莲花山公园', 'Lianhua Shan Gongyuan', '深圳市福田区红荔路', '福田区', '全天开放', 0.00, '免费，山顶看全城', '城市公园', '地铁3号线莲花村站', '市中心山顶公园，俯瞰福田CBD。【周边推荐美食】粤菜、客家菜、椰子鸡。'),
('欢乐谷', 'Huanle Gu', '深圳市南山区侨城西街18号', '南山区', '09:30-22:00', 230.00, '过山车刺激', '主题乐园', '地铁1号线世界之窗站', '刺激游乐项目，适合年轻人。【周边推荐美食】快餐、奶茶、小吃、粤菜。');