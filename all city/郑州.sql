-- 郑州景点信息总表
CREATE TABLE IF NOT EXISTS `zhengzhou_scenic_spots` (
    `id` INT UNSIGNED AUTO_INCREMENT COMMENT '自增主键ID（无业务意义）' ,
    `spot_name` VARCHAR(100) NOT NULL COMMENT '景点名称（唯一）',
    `pinyin_name` VARCHAR(200) DEFAULT '' COMMENT '景点拼音（方便检索）',
    `location` VARCHAR(200) NOT NULL COMMENT '详细地址',
    `district` VARCHAR(50) NOT NULL COMMENT '所属行政区',
    `opening_hours` VARCHAR(300) NOT NULL COMMENT '开放时间',
    `ticket_price` DECIMAL(10,2) DEFAULT 0.00 COMMENT '门票价格',
    `ticket_note` VARCHAR(300) DEFAULT '' COMMENT '门票备注',
    `category` VARCHAR(50) NOT NULL COMMENT '景点类别',
    `traffic` VARCHAR(500) DEFAULT '' COMMENT '交通方式',
    `description` TEXT COMMENT '景点简介（含周边美食）',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_spot_name` (`spot_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='郑州核心景点信息总表';

INSERT INTO `zhengzhou_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('少林寺', 'Shaolin Si', '郑州市登封市嵩山五乳峰下', '登封市', '08:00-17:00（冬季16:30闭馆）', 80.00, '学生半价，武术表演另收费', '佛教寺院', '郑州汽车客运中心站大巴直达', '禅宗祖庭，少林功夫发源地，有塔林、初祖庵等，武术表演震撼。【周边推荐美食】烩面、胡辣汤、羊肉汤、登封炒刀削面。'),
('嵩山', 'Song Shan', '郑州市登封市', '登封市', '07:30-17:30', 80.00, '联票含少林寺', '山岳景观', '自驾或乘旅游专线', '五岳中的中岳，分为太室山、少室山，有中岳庙、嵩阳书院等。【周边推荐美食】嵩山农家菜、豆腐菜、手工面。'),
('河南博物院', 'Henansheng Bowuguan', '郑州市金水区农业路8号', '金水区', '09:00-17:00（周一闭馆）', 0.00, '需预约，贾湖骨笛、妇好鸮尊必看', '博物馆', '地铁2号线关虎屯站', '馆藏丰富，展现中原五千年文明，有大量商周青铜器。【周边推荐美食】烩面、胡辣汤、水煎包、油馍头。'),
('二七纪念塔', 'Erqi Jinian Ta', '郑州市二七区二七广场', '二七区', '09:00-17:00', 0.00, '免费，登塔需预约', '纪念建筑', '地铁1号线二七广场站', '纪念京汉铁路工人大罢工，双塔造型，是郑州地标。【周边推荐美食】萧记烩面、合记烩面、胡辣汤、肉盒。'),
('方特欢乐世界', 'Fangte', '郑州市中牟县郑开大道与人文路交叉口', '中牟县', '09:00-18:00（节假日延长）', 280.00, '学生老人优惠，提前购票', '主题乐园', '地铁3号线转公交', '大型高科技主题乐园，适合亲子游玩，有过山车、4D影院等。【周边推荐美食】园内快餐、中牟西瓜、烩面。');