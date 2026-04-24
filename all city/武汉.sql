-- 武汉景点信息总表
CREATE TABLE IF NOT EXISTS `wuhan_scenic_spots` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='武汉核心景点信息总表';

INSERT INTO `wuhan_scenic_spots`
(`spot_name`, `pinyin_name`, `location`, `district`, `opening_hours`, `ticket_price`, `ticket_note`, `category`, `traffic`, `description`)
VALUES
('黄鹤楼', 'Huanghelou', '武汉市武昌区蛇山西山坡特1号', '武昌区', '08:30-17:00（冬季17:00闭馆）', 70.00, '学生半价，登楼俯瞰长江', '古建筑', '地铁5号线司门口黄鹤楼站', '天下绝景，江南三大名楼之首，历代文人墨客题咏之地。【周边推荐美食】热干面、豆皮、面窝、油焖大虾。'),
('东湖生态旅游风景区', 'Donghu Fengjingqu', '武汉市武昌区沿湖大道16号', '武昌区', '全天开放，核心景区07:30-17:30', 0.00, '磨山景区另收费', '自然湖泊', '地铁8号线梨园站', '中国最大城中湖，绿道骑行胜地，有磨山、听涛景区。【周边推荐美食】武昌鱼、清蒸鳊鱼、湖鲜、楚菜。'),
('户部巷', 'Hubu Xiang', '武汉市武昌区自由路', '武昌区', '全天开放（小吃店06:00-22:00）', 0.00, '免费，小吃自费', '美食街区', '地铁5号线司门口站', '武汉著名小吃街，汇聚各类汉味早点。【周边推荐美食】热干面、糊汤粉、油饼包烧卖、欢喜坨。'),
('长江大桥', 'Changjiang Daqiao', '武汉市武昌区与汉阳区之间', '武昌区/汉阳区', '全天开放，步行免费', 0.00, '可上桥步行看江景', '现代建筑', '地铁2号线积玉桥站', '新中国首座长江大桥，公路铁路双层桥，夜景壮观。【周边推荐美食】汉阳腰花面、汉口烧麦、小龙虾。'),
('湖北省博物馆', 'Hubeisheng Bowuguan', '武汉市武昌区东湖路160号', '武昌区', '09:00-17:00（周一闭馆）', 0.00, '需预约，曾侯乙编钟必看', '博物馆', '地铁8号线省博湖北日报站', '馆藏丰富，有曾侯乙编钟、越王勾践剑等国宝级文物。【周边推荐美食】楚菜、洪湖莲藕汤、糯米鸡。');