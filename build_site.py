#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import ssl
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DOC = ROOT / "历史拐点小人物_分层整理.md"
OUT_HTML = ROOT / "index.html"
CONFIG_PATH = ROOT / "site_config.json"
IMG_DIR = ROOT / "assets" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SITE_CONFIG = {
    "ga4_measurement_id": "",
    "cloudflare_beacon_token": "",
    "adsense_client": "",
    "adsense_slot_top": "",
}

ENTRIES = [
    # 古代
    {"period": "古代", "country": "中国", "name": "陈胜", "name_en": "Chen Sheng", "identity": "戍卒", "turning_point": "秦末统治危机（前209）", "action": "在大泽乡以“误期必死”为背景发动起义，公开挑战秦法", "impact": "反秦战争迅速扩散，秦帝国在短期内走向崩解", "wiki": "Chen Sheng"},
    {"period": "古代", "country": "中国", "name": "吴广", "name_en": "Wu Guang", "identity": "戍卒", "turning_point": "秦末统治危机（前209）", "action": "与陈胜共同组织底层戍卒，从求生反抗转为集体起兵", "impact": "底层动员逻辑被复制，平民反抗进入历史主舞台", "wiki": "Wu Guang"},
    {"period": "古代", "country": "中国", "name": "荆轲", "name_en": "Jing Ke", "identity": "游侠", "turning_point": "战国终局（前227）", "action": "入秦行刺秦王，试图阻断秦统一进程", "impact": "刺杀失败后秦国加速东进，六国抗秦空间进一步收缩", "wiki": "Jing Ke"},
    {"period": "古代", "country": "中国", "name": "张角", "name_en": "Zhang Jue", "identity": "民间宗教领袖", "turning_point": "东汉晚期失序（184）", "action": "以太平道发动黄巾起义，整合乡里底层不满", "impact": "中央权威被重创，地方军政坐大并加速东汉瓦解", "wiki": "Zhang Jue"},
    {"period": "古代", "country": "中国", "name": "黄巢", "name_en": "Huang Chao", "identity": "私盐贩出身起义者", "turning_point": "晚唐崩解（9世纪末）", "action": "率起义军攻入长安，迫使皇帝出逃", "impact": "唐廷统治能力被打穿，藩镇化与军阀化进一步深化", "wiki": "Huang Chao"},
    {"period": "古代", "country": "中国", "name": "方腊", "name_en": "Fang La", "identity": "民变领袖", "turning_point": "北宋财政与地方危机（1120）", "action": "在江南组织大规模反抗，短期控制多地", "impact": "宋廷军政资源被迫南调，王朝脆弱性显著暴露", "wiki": "Fang La"},
    {"period": "古代", "country": "古罗马", "name": "斯巴达克斯", "name_en": "Spartacus", "identity": "角斗士奴隶", "turning_point": "罗马共和国扩张高峰", "action": "领导奴隶起义，持续冲击意大利本土治安与军政秩序", "impact": "奴隶制风险被放大，后世反压迫叙事长期以其为象征", "wiki": "Spartacus"},
    {"period": "古代", "country": "古希腊", "name": "伊菲阿尔特斯", "name_en": "Ephialtes", "identity": "地方向导", "turning_point": "温泉关战役（前480）", "action": "向波斯军泄露绕后山路", "impact": "联军防线被突破，温泉关阻击战提前终结", "wiki": "Ephialtes of Trachis"},
    {"period": "古代", "country": "英格兰", "name": "沃特·泰勒", "name_en": "Wat Tyler", "identity": "工匠出身起义领袖", "turning_point": "英格兰农民起义（1381）", "action": "率农民军进逼伦敦，要求减税与限制农奴义务", "impact": "起义虽败，但封建统治方式被迫调整", "wiki": "Wat Tyler"},
    {"period": "古代", "country": "英格兰", "name": "约翰·鲍尔", "name_en": "John Ball", "identity": "平民神父", "turning_point": "英格兰农民起义（1381）", "action": "以布道语言传播平等观念，为起义提供思想合法性", "impact": "平民政治话语持续沉淀，影响后续社会运动", "wiki": "John Ball (priest)"},
    {"period": "古代", "country": "英格兰", "name": "杰克·凯德", "name_en": "Jack Cade", "identity": "平民起义领袖", "turning_point": "兰开斯特王朝危机（1450）", "action": "发动反腐与反税起义并进入伦敦", "impact": "王权失灵被公开化，内战前夜的裂缝进一步扩大", "wiki": "Jack Cade"},
    {"period": "古代", "country": "英格兰", "name": "杰克·斯特劳", "name_en": "Jack Straw", "identity": "农民起义代表人物", "turning_point": "英格兰农民起义（1381）", "action": "参与组织城市与乡村底层联合抗税", "impact": "征税合法性问题被迫进入政治中心", "wiki": "Jack Straw (rebel leader)"},
    {"period": "古代", "country": "法国", "name": "贞德", "name_en": "Joan of Arc", "identity": "农家少女", "turning_point": "百年战争后期", "action": "参与奥尔良解围并提振法军士气", "impact": "王权加冕进程被推动，法兰西国家认同得到强化", "wiki": "Joan of Arc"},
    {"period": "古代", "country": "法国", "name": "纪尧姆·卡尔", "name_en": "Guillaume Cale", "identity": "农民起义领袖", "turning_point": "百年战争财政压力（1358）", "action": "领导札克雷起义反抗封建剥夺", "impact": "贵族与王权意识到底层暴动的制度风险", "wiki": "Guillaume Cale"},
    {"period": "古代", "country": "波希米亚（今捷克）", "name": "扬·胡斯", "name_en": "Jan Hus", "identity": "大学教师与神职人员", "turning_point": "教会权威危机（1415）", "action": "批评教会腐败并在审判后被处火刑", "impact": "胡斯战争爆发，欧洲宗教改革前史被改写", "wiki": "Jan Hus"},
    {"period": "古代", "country": "法兰西/十字军世界", "name": "彼得隐士", "name_en": "Peter the Hermit", "identity": "平民布道者", "turning_point": "第一次十字军东征前夜", "action": "发动大规模平民宗教动员", "impact": "十字军行动被提前推入不可逆轨道", "wiki": "Peter the Hermit"},
    {"period": "古代", "country": "意大利（佛罗伦萨）", "name": "米凯莱·迪兰多", "name_en": "Michele di Lando", "identity": "羊毛工", "turning_point": "乔姆皮起义（1378）", "action": "代表无行会工人进入城市权力中心", "impact": "劳动阶层政治代表权问题被提前提出", "wiki": "Michele di Lando"},
    {"period": "古代", "country": "神圣罗马帝国", "name": "汉斯·伯姆", "name_en": "Hans Bohm", "identity": "牧羊青年", "turning_point": "15世纪末基层宗教动员", "action": "以宗教宣讲组织农民与贫民集结", "impact": "诸侯与教会对民间动员的警惕显著提高", "wiki": "Hans B\u00f6hm"},
    {"period": "古代", "country": "意大利（佛罗伦萨）", "name": "萨沃纳罗拉", "name_en": "Savonarola", "identity": "修士", "turning_point": "文艺复兴晚期城市危机", "action": "以布道短期影响佛罗伦萨政治与社会风气", "impact": "宗教伦理与世俗治理边界被重新争论", "wiki": "Girolamo Savonarola"},

    # 近代
    {"period": "近代", "country": "德意志", "name": "马丁·路德", "name_en": "Martin Luther", "identity": "修士与神学教师", "turning_point": "宗教改革开端（1517）", "action": "公开批评赎罪券并挑战教会权威", "impact": "欧洲宗教统一结构断裂，近代国家秩序重组", "wiki": "Martin Luther"},
    {"period": "近代", "country": "德意志", "name": "托马斯·闵采尔", "name_en": "Thomas Muntzer", "identity": "神职人员", "turning_point": "德意志农民战争（1524-1525）", "action": "把宗教改革语言转化为社会平等动员", "impact": "改革与革命边界被迫重划", "wiki": "Thomas M\u00fcntzer"},
    {"period": "近代", "country": "英国", "name": "盖伊·福克斯", "name_en": "Guy Fawkes", "identity": "下级军人", "turning_point": "火药阴谋案（1605）", "action": "参与炸毁议会计划并被捕", "impact": "国家安全与宗教忠诚机制被长期强化", "wiki": "Guy Fawkes"},
    {"period": "近代", "country": "英国", "name": "艾米莉·戴维森", "name_en": "Emily Davison", "identity": "女性参政运动者", "turning_point": "英国妇女参政运动高峰（1913）", "action": "在德比赛马现场以身体抗争制造公共震动", "impact": "女性政治权利议题被推向全国焦点", "wiki": "Emily Davison"},
    {"period": "近代", "country": "美国", "name": "克里斯普斯·阿塔克斯", "name_en": "Crispus Attucks", "identity": "码头工人", "turning_point": "波士顿惨案（1770）", "action": "在街头冲突中遇害并被广泛纪念", "impact": "反英动员情绪升级并走向独立战争", "wiki": "Crispus Attucks"},
    {"period": "近代", "country": "美国", "name": "约翰·布朗", "name_en": "John Brown", "identity": "激进废奴者", "turning_point": "哈珀斯费里突袭（1859）", "action": "袭击兵工厂试图引发奴隶起义", "impact": "南北互信坍塌并加速内战到来", "wiki": "John Brown (abolitionist)"},
    {"period": "近代", "country": "法国", "name": "卡米耶·德穆兰", "name_en": "Camille Desmoulins", "identity": "律师与记者", "turning_point": "法国大革命爆发（1789）", "action": "街头演说号召市民武装", "impact": "攻占巴士底狱前后的动员被快速点燃", "wiki": "Camille Desmoulins"},
    {"period": "近代", "country": "法国", "name": "夏洛特·科黛", "name_en": "Charlotte Corday", "identity": "平民女性", "turning_point": "法国革命激进化（1793）", "action": "刺杀马拉以图遏制政治暴力", "impact": "革命内斗反而升级并强化清洗逻辑", "wiki": "Charlotte Corday"},
    {"period": "近代", "country": "法国", "name": "奥朗普·德·古热", "name_en": "Olympe de Gouges", "identity": "作家", "turning_point": "革命时期权利重构", "action": "发表《女权与女公民权宣言》", "impact": "现代公民权讨论被迫纳入性别维度", "wiki": "Olympe de Gouges"},
    {"period": "近代", "country": "海地", "name": "杜蒂·布克曼", "name_en": "Dutty Boukman", "identity": "奴隶起义动员者", "turning_point": "海地革命前夜（1791）", "action": "组织誓约与跨种植园起义", "impact": "海地独立进程被触发并冲击奴隶制度", "wiki": "Dutty Boukman"},
    {"period": "近代", "country": "印度", "name": "曼加尔·潘迪", "name_en": "Mangal Pandey", "identity": "殖民军土兵", "turning_point": "1857年印度大起义", "action": "向英军军官开火并公开反抗", "impact": "起义扩散并导致英国改组对印统治", "wiki": "Mangal Pandey"},
    {"period": "近代", "country": "日本", "name": "中滨万次郎", "name_en": "Nakahama Manjiro", "identity": "渔民", "turning_point": "幕末开国认知转型", "action": "漂流海外后带回航海与世界信息", "impact": "幕末精英对外部世界的判断被显著刷新", "wiki": "Nakahama Manjir\u014d"},
    {"period": "近代", "country": "日本", "name": "吉田松阴", "name_en": "Yoshida Shoin", "identity": "下级武士与教师", "turning_point": "幕末倒幕网络形成", "action": "通过私塾培养并连接维新关键人才", "impact": "倒幕思想与行动网络获得持续动员力", "wiki": "Yoshida Sh\u014din"},
    {"period": "近代", "country": "日本", "name": "坂本龙马", "name_en": "Sakamoto Ryoma", "identity": "下级武士", "turning_point": "幕末政权转移", "action": "斡旋萨长同盟并推动大政奉还方案", "impact": "明治维新进程被加速并降低内战成本", "wiki": "Sakamoto Ry\u014dma"},
    {"period": "近代", "country": "俄国", "name": "格奥尔基·加蓬", "name_en": "Georgy Gapon", "identity": "神父", "turning_point": "1905年革命前夜", "action": "组织工人请愿赴冬宫并遭镇压", "impact": "“流血星期日”触发帝俄革命浪潮", "wiki": "Georgy Gapon"},
    {"period": "近代", "country": "俄国", "name": "维拉·扎苏里奇", "name_en": "Vera Zasulich", "identity": "激进分子", "turning_point": "帝俄政治暴力升级（1878）", "action": "枪击彼得堡市长并在审判中获无罪", "impact": "激进派与国家镇压双向升级", "wiki": "Vera Zasulich"},
    {"period": "近代", "country": "俄国", "name": "索菲娅·佩罗夫斯卡娅", "name_en": "Sofia Perovskaya", "identity": "地下组织者", "turning_point": "沙皇遇刺（1881）", "action": "参与并指挥刺杀亚历山大二世行动", "impact": "帝俄改革窗口收缩并转向高压", "wiki": "Sofia Perovskaya"},
    {"period": "近代", "country": "墨西哥", "name": "米格尔·伊达尔戈", "name_en": "Miguel Hidalgo", "identity": "乡镇神父", "turning_point": "墨西哥独立战争开端（1810）", "action": "发出“多洛雷斯呼声”号召反殖民起义", "impact": "独立战争进入群众动员阶段", "wiki": "Miguel Hidalgo y Costilla"},
    {"period": "近代", "country": "爱尔兰", "name": "詹姆斯·康诺利", "name_en": "James Connolly", "identity": "工运组织者", "turning_point": "复活节起义（1916）", "action": "从劳工政治转入武装反英行动", "impact": "处决效应反转舆论并加速独立运动", "wiki": "James Connolly"},
    {"period": "近代", "country": "埃及", "name": "艾哈迈德·乌拉比", "name_en": "Ahmed Urabi", "identity": "农家出身军官", "turning_point": "埃及主权危机（1882）", "action": "发起反特权与反外债控制运动", "impact": "英国长期占领与埃及民族主义并行强化", "wiki": "Ahmed Urabi"},
    {"period": "近代", "country": "意大利（那不勒斯）", "name": "马萨涅洛", "name_en": "Masaniello", "identity": "渔民", "turning_point": "反税暴动（1647）", "action": "把市场骚动升级为城市政治危机", "impact": "近代城市财政统治风险被充分暴露", "wiki": "Masaniello"},
    {"period": "近代", "country": "加拿大", "name": "路易·里尔", "name_en": "Louis Riel", "identity": "梅蒂斯社群组织者", "turning_point": "加拿大西部扩张冲突", "action": "两次领导社群反抗联邦政策", "impact": "联邦国家中的族群权利问题长期制度化", "wiki": "Louis Riel"},
    {"period": "近代", "country": "菲律宾", "name": "安德烈斯·博尼法西奥", "name_en": "Andres Bonifacio", "identity": "仓库职员出身革命者", "turning_point": "菲律宾反殖民革命（1896）", "action": "创建卡蒂普南并发动群众武装", "impact": "独立革命由精英改革转向全民政治", "wiki": "Andr\u00e9s Bonifacio"},
    {"period": "近代", "country": "中国", "name": "李自成", "name_en": "Li Zicheng", "identity": "驿卒出身起义者", "turning_point": "明清鼎革（1644）", "action": "攻入北京并终结明廷核心统治", "impact": "王朝更替进入不可逆阶段", "wiki": "Li Zicheng"},
    {"period": "近代", "country": "中国", "name": "秋瑾", "name_en": "Qiu Jin", "identity": "教师与革命者", "turning_point": "清末革命动员（1907）", "action": "参与反清组织并以牺牲激发舆论", "impact": "革命叙事的社会与性别动员力显著提升", "wiki": "Qiu Jin"},
    {"period": "近代", "country": "中国", "name": "熊秉坤", "name_en": "Xiong Bingkun", "identity": "新军士兵", "turning_point": "辛亥革命爆发（1911）", "action": "参与武昌起义早期关键军事行动", "impact": "清廷统治快速瓦解并走向共和", "wiki": "Xiong Bingkun"},
    {"period": "近代", "country": "中国", "name": "林觉民", "name_en": "Lin Juemin", "identity": "青年革命者", "turning_point": "黄花岗起义（1911）", "action": "赴义前留下《与妻书》并参加武装起义", "impact": "革命牺牲的情感动员在报刊时代大幅放大", "wiki": "Lin Juemin"},
    {"period": "近代", "country": "塞尔维亚", "name": "加夫里洛·普林西普", "name_en": "Gavrilo Princip", "identity": "学生", "turning_point": "一战前夜（1914）", "action": "在萨拉热窝刺杀奥匈皇储", "impact": "同盟体系连锁开战并重塑20世纪", "wiki": "Gavrilo Princip"},
    {"period": "近代", "country": "古巴", "name": "何塞·马蒂", "name_en": "Jose Marti", "identity": "记者与诗人", "turning_point": "古巴独立战争前夜", "action": "组织流亡网络并回国参战", "impact": "独立叙事从反殖民扩展到反依附", "wiki": "Jos\u00e9 Mart\u00ed"},
    {"period": "近代", "country": "美国", "name": "艾达·B·威尔斯", "name_en": "Ida B. Wells", "identity": "调查记者", "turning_point": "美国重建后种族暴力高发", "action": "系统揭露私刑与种族恐怖机制", "impact": "反私刑与民权运动获得事实基础", "wiki": "Ida B. Wells"},

    # 现代
    {"period": "现代", "country": "美国", "name": "罗莎·帕克斯", "name_en": "Rosa Parks", "identity": "缝纫工", "turning_point": "民权运动转折（1955）", "action": "拒绝公交让座并被逮捕", "impact": "蒙哥马利抵制运动启动并推动去隔离", "wiki": "Rosa Parks"},
    {"period": "现代", "country": "美国", "name": "克劳黛特·科尔文", "name_en": "Claudette Colvin", "identity": "学生", "turning_point": "民权诉讼前奏（1955）", "action": "更早拒绝让座并参与关键诉讼链条", "impact": "公交隔离违宪判决获得基础原告支撑", "wiki": "Claudette Colvin"},
    {"period": "现代", "country": "美国", "name": "丹尼尔·艾尔斯伯格", "name_en": "Daniel Ellsberg", "identity": "政策分析员", "turning_point": "越战信任危机（1971）", "action": "披露“五角大楼文件”", "impact": "媒体监督与行政问责被显著强化", "wiki": "Daniel Ellsberg"},
    {"period": "现代", "country": "美国", "name": "马克·费尔特", "name_en": "Mark Felt", "identity": "FBI官员", "turning_point": "水门事件（1972-1974）", "action": "匿名向媒体提供关键线索", "impact": "总统问责机制加速并导致政局逆转", "wiki": "Mark Felt"},
    {"period": "现代", "country": "美国", "name": "艾米特·蒂尔", "name_en": "Emmett Till", "identity": "少年", "turning_point": "民权运动前夜（1955）", "action": "其遇害与公开葬礼影像震动全国", "impact": "种族暴力问题从地方化转为全国议程", "wiki": "Emmett Till"},
    {"period": "现代", "country": "美国", "name": "罗德尼·金", "name_en": "Rodney King", "identity": "普通市民", "turning_point": "执法暴力影像化（1991）", "action": "遭警察殴打录像公开传播", "impact": "警务改革与种族正义讨论全面升级", "wiki": "Rodney King"},
    {"period": "现代", "country": "美国", "name": "凯瑟琳·冈恩", "name_en": "Katharine Gun", "identity": "情报翻译员", "turning_point": "伊拉克战争前夕（2003）", "action": "泄露涉联合国监听备忘录", "impact": "参战正当性与情报政治被长期质疑", "wiki": "Katharine Gun"},
    {"period": "现代", "country": "美国", "name": "切尔西·曼宁", "name_en": "Chelsea Manning", "identity": "情报分析员", "turning_point": "反恐战争信息披露（2010）", "action": "提供战地日志与外交电报", "impact": "机密边界、吹哨伦理与战争透明度争议升级", "wiki": "Chelsea Manning"},
    {"period": "现代", "country": "美国", "name": "爱德华·斯诺登", "name_en": "Edward Snowden", "identity": "技术外包人员", "turning_point": "数字监控争议（2013）", "action": "披露大规模电子监控项目", "impact": "全球隐私立法与加密实践被重塑", "wiki": "Edward Snowden"},
    {"period": "现代", "country": "美国", "name": "凯伦·丝克伍德", "name_en": "Karen Silkwood", "identity": "核工厂工人", "turning_point": "核工业安全争议（1974）", "action": "揭露安全违规并在途中离奇身亡", "impact": "核安全监管与工人吹哨议题被推上台面", "wiki": "Karen Silkwood"},
    {"period": "现代", "country": "美国", "name": "乔治·弗洛伊德", "name_en": "George Floyd", "identity": "普通劳动者", "turning_point": "全球反警暴抗议（2020）", "action": "执法致死影像引发跨国示威", "impact": "警务问责与结构性种族议题进入政策议程", "wiki": "George Floyd"},
    {"period": "现代", "country": "苏联", "name": "瓦西里·阿尔希波夫", "name_en": "Vasili Arkhipov", "identity": "潜艇军官", "turning_point": "古巴导弹危机（1962）", "action": "在高压对峙中反对发射核鱼雷", "impact": "核冲突升级链被关键性阻断", "wiki": "Vasily Arkhipov"},
    {"period": "现代", "country": "苏联", "name": "斯坦尼斯拉夫·彼得罗夫", "name_en": "Stanislav Petrov", "identity": "预警值班军官", "turning_point": "核误报危机（1983）", "action": "判断系统告警为误报并未升级", "impact": "潜在核报复链条被避免", "wiki": "Stanislav Petrov"},
    {"period": "现代", "country": "苏联", "name": "瓦列里·列加索夫", "name_en": "Valery Legasov", "identity": "科学家", "turning_point": "切尔诺贝利事故（1986）", "action": "推动事故信息公开与技术反思", "impact": "核安全制度与公共透明压力上升", "wiki": "Valery Legasov"},
    {"period": "现代", "country": "德国（东德）", "name": "京特·沙博夫斯基", "name_en": "Gunter Schabowski", "identity": "中层官员", "turning_point": "柏林墙开放（1989）", "action": "发布会口误称新规立即生效", "impact": "关口实质放开并加速冷战终局", "wiki": "G\u00fcnter Schabowski"},
    {"period": "现代", "country": "德国（东德）", "name": "哈拉尔德·耶格尔", "name_en": "Harald Jager", "identity": "边检官", "turning_point": "柏林墙当夜失效（1989）", "action": "在现场压力下决定放行人群", "impact": "墙体控制链条被执行层打断", "wiki": "Harald J\u00e4ger"},
    {"period": "现代", "country": "德国（东德）", "name": "康拉德·舒曼", "name_en": "Conrad Schumann", "identity": "边防士兵", "turning_point": "柏林墙修建初期（1961）", "action": "越墙投奔西柏林并被拍下历史照片", "impact": "东德边境合法性在舆论战中受重创", "wiki": "Conrad Schumann"},
    {"period": "现代", "country": "德国", "name": "索菲·朔尔", "name_en": "Sophie Scholl", "identity": "学生", "turning_point": "纳粹统治下抵抗（1943）", "action": "参与“白玫瑰”反战传单行动", "impact": "战后德国公民抵抗伦理的重要象征形成", "wiki": "Sophie Scholl"},
    {"period": "现代", "country": "德国", "name": "格奥尔格·艾尔塞尔", "name_en": "Georg Elser", "identity": "木匠", "turning_point": "纳粹扩张前夜（1939）", "action": "独自策划爆炸刺杀希特勒未遂", "impact": "“普通人主动抵抗”成为后世核心反思议题", "wiki": "Georg Elser"},
    {"period": "现代", "country": "德国", "name": "本诺·奥内索格", "name_en": "Benno Ohnesorg", "identity": "学生", "turning_point": "西德学生运动转折（1967）", "action": "抗议中遭警察枪击身亡", "impact": "西德青年政治与社会批判浪潮全面升级", "wiki": "Benno Ohnesorg"},
    {"period": "现代", "country": "韩国", "name": "全泰壹", "name_en": "Jeon Tae-il", "identity": "青年裁缝", "turning_point": "劳工运动转折（1970）", "action": "以自焚抗议血汗工厂制度", "impact": "韩国劳工权益与民主化议程被显著推进", "wiki": "Jeon Tae-il"},
    {"period": "现代", "country": "韩国", "name": "金朱烈", "name_en": "Kim Ju-yul", "identity": "学生", "turning_point": "四月革命（1960）", "action": "其死亡证据引爆全国反舞弊示威", "impact": "李承晚政权垮台并触发政局重组", "wiki": "Kim Ju-yul"},
    {"period": "现代", "country": "韩国", "name": "李韩烈", "name_en": "Lee Han-yeol", "identity": "学生", "turning_point": "六月民主抗争（1987）", "action": "示威中重伤去世并引发大规模悼念", "impact": "总统直选改革被迫落地", "wiki": "Lee Han-yeol"},
    {"period": "现代", "country": "韩国", "name": "朴钟哲", "name_en": "Park Jong-cheol", "identity": "大学生", "turning_point": "威权统治危机（1987）", "action": "审讯致死案曝光", "impact": "跨阶层抗争合流并加速民主化", "wiki": "Park Jong-chul"},
    {"period": "现代", "country": "韩国", "name": "柳宽顺", "name_en": "Yu Gwan-sun", "identity": "学生", "turning_point": "三一运动（1919）", "action": "在地方持续组织反殖民示威", "impact": "朝鲜半岛独立记忆与社会动员被长期塑造", "wiki": "Yu Gwan-sun"},
    {"period": "现代", "country": "突尼斯", "name": "穆罕默德·布瓦吉吉", "name_en": "Mohamed Bouazizi", "identity": "街头小贩", "turning_point": "阿拉伯之春开端（2010）", "action": "因执法冲突自焚抗议", "impact": "突尼斯政局巨变并外溢至中东多国", "wiki": "Mohamed Bouazizi"},
    {"period": "现代", "country": "捷克斯洛伐克", "name": "扬·帕拉赫", "name_en": "Jan Palach", "identity": "大学生", "turning_point": "“正常化”时期抗议（1969）", "action": "以自焚抗议政治压制", "impact": "其记忆在1989年前后再度成为动员节点", "wiki": "Jan Palach"},
    {"period": "现代", "country": "捷克斯洛伐克", "name": "扬·奥普莱塔尔", "name_en": "Jan Opletal", "identity": "医学生", "turning_point": "纳粹占领下学生抗争（1939）", "action": "抗议受伤后身亡并引发更大示威", "impact": "学生抵抗日记忆跨代延续", "wiki": "Jan Opletal"},
    {"period": "现代", "country": "南非", "name": "赫克托·彼得森", "name_en": "Hector Pieterson", "identity": "学生", "turning_point": "索韦托起义（1976）", "action": "示威中遇害并被摄影记录", "impact": "国际反种族隔离压力大幅上升", "wiki": "Hector Pieterson"},
    {"period": "现代", "country": "南非", "name": "史蒂夫·比科", "name_en": "Steve Biko", "identity": "青年活动者", "turning_point": "反种族隔离运动升级（1977）", "action": "羁押中死亡激发国内外愤怒", "impact": "黑人意识运动与国际制裁被加强", "wiki": "Steve Biko"},
    {"period": "现代", "country": "巴西", "name": "奇科·门德斯", "name_en": "Chico Mendes", "identity": "橡胶工人", "turning_point": "亚马孙开发冲突（1988）", "action": "组织非暴力围堵抵抗毁林并遭暗杀", "impact": "生态与社区权利议题进入全球政治中心", "wiki": "Chico Mendes"},
    {"period": "现代", "country": "尼日利亚", "name": "肯·萨罗-维瓦", "name_en": "Ken Saro-Wiwa", "identity": "作家与地方活动者", "turning_point": "资源开发与人权冲突（1995）", "action": "揭露石油污染与社区受损后被处决", "impact": "企业责任与环境正义议题国际化", "wiki": "Ken Saro-Wiwa"},
    {"period": "现代", "country": "阿根廷", "name": "阿苏塞娜·比利亚弗洛尔", "name_en": "Azucena Villaflor", "identity": "家庭主妇", "turning_point": "军政府“被失踪者”危机", "action": "发起五月广场母亲持续公开抗议", "impact": "人权追索与真相机制在转型后得以推进", "wiki": "Azucena Villaflor"},
    {"period": "现代", "country": "伊朗", "name": "马赫萨·阿米尼", "name_en": "Mahsa Amini", "identity": "普通青年女性", "turning_point": "全国抗议浪潮（2022）", "action": "拘押后死亡引发“女性、生命、自由”运动", "impact": "性别治理与国家合法性争论长期化", "wiki": "Mahsa Amini"},
    {"period": "现代", "country": "伊朗", "name": "内达·阿迦-苏丹", "name_en": "Neda Agha-Soltan", "identity": "青年女性", "turning_point": "伊朗选后抗议（2009）", "action": "街头遇害画面被全球传播", "impact": "选举合法性与国家暴力问题持续国际化", "wiki": "Neda Agha-Soltan"},
    {"period": "现代", "country": "叙利亚", "name": "哈姆扎·哈提卜", "name_en": "Hamza al-Khatib", "identity": "少年", "turning_point": "叙利亚抗议初期（2011）", "action": "拘押后死亡影像引发全国震动", "impact": "局部示威快速升级为全国性危机", "wiki": "Hamza al-Khatib"},
    {"period": "现代", "country": "乌克兰", "name": "谢尔盖·尼戈扬", "name_en": "Serhiy Nigoyan", "identity": "青年抗议者", "turning_point": "广场运动升级（2014）", "action": "成为最早遇害者之一", "impact": "抗争叙事从政治谈判转向生死与尊严", "wiki": "Serhiy Nigoyan"},
    {"period": "现代", "country": "越南", "name": "释广德", "name_en": "Thich Quang Duc", "identity": "僧人", "turning_point": "南越政权危机（1963）", "action": "街头自焚抗议宗教压制", "impact": "国际舆论与外交支持结构迅速变化", "wiki": "Th\u00edch Qu\u1ea3ng \u0110\u1ee9c"},
    {"period": "现代", "country": "越南", "name": "潘氏金福", "name_en": "Phan Thi Kim Phuc", "identity": "平民儿童", "turning_point": "越战舆论拐点（1972）", "action": "凝固汽油弹照片中的幸存者", "impact": "战争道德代价被全球公众直观看见", "wiki": "Phan Th\u1ecb Kim Ph\u00fac"},
    {"period": "现代", "country": "以色列", "name": "莫迪凯·瓦努努", "name_en": "Mordechai Vanunu", "identity": "核设施技术员", "turning_point": "中东核透明争议（1986）", "action": "披露核计划细节", "impact": "地区核扩散与民主监督议题长期升温", "wiki": "Mordechai Vanunu"},
    {"period": "现代", "country": "英国（北爱）", "name": "博比·桑兹", "name_en": "Bobby Sands", "identity": "囚犯与政治活动者", "turning_point": "北爱冲突（1981）", "action": "绝食并在期间当选议员后身亡", "impact": "共和派策略向选举政治并轨", "wiki": "Bobby Sands"},
    {"period": "现代", "country": "波兰", "name": "安娜·瓦连蒂诺维奇", "name_en": "Anna Walentynowicz", "identity": "造船厂工人", "turning_point": "团结工会崛起（1980）", "action": "被解雇引发全厂罢工并外溢全国", "impact": "东欧体制转轨链条被提前触发", "wiki": "Anna Walentynowicz"},
    {"period": "现代", "country": "波兰", "name": "扬·卡尔斯基", "name_en": "Jan Karski", "identity": "地下信使", "turning_point": "二战灭绝罪行见证传播", "action": "将犹太区与屠杀信息传递至盟国", "impact": "战后人权记忆与证词伦理深受影响", "wiki": "Jan Karski"},
    {"period": "现代", "country": "波兰", "name": "耶日·波别乌什科", "name_en": "Jerzy Popieluszko", "identity": "神父", "turning_point": "波兰戒严期（1984）", "action": "支持工运并遭安全部门绑架杀害", "impact": "威权政权道德合法性进一步崩塌", "wiki": "Jerzy Popie\u0142uszko"},
    {"period": "现代", "country": "东德", "name": "彼得·费希特", "name_en": "Peter Fechter", "identity": "青年工人", "turning_point": "柏林墙人道危机（1962）", "action": "越墙中枪后失救身亡", "impact": "边境暴力的国际舆论压力骤增", "wiki": "Peter Fechter"},
    {"period": "现代", "country": "中国", "name": "孙志刚", "name_en": "Sun Zhigang", "identity": "普通公民", "turning_point": "法治纠偏节点（2003）", "action": "收容死亡案引发全国法律与舆论讨论", "impact": "收容遣送制度被废止并推动权利保障", "wiki": "Sun Zhigang incident"},
    {"period": "现代", "country": "中国", "name": "“坦克人”", "name_en": "Tank Man", "identity": "身份未最终确认的普通市民", "turning_point": "1989年北京街头", "action": "独自阻挡坦克纵队前进", "impact": "成为全球传播的个人抵抗象征影像", "wiki": "Tank Man"},
    {"period": "现代", "country": "中国", "name": "张志新", "name_en": "Zhang Zhixin", "identity": "普通干部", "turning_point": "政治高压反思", "action": "因公开异议遭长期迫害并被处决", "impact": "改革后平反推动社会反思程序与权利边界", "wiki": "Zhang Zhixin"},
    {"period": "现代", "country": "中国", "name": "李文亮", "name_en": "Li Wenliang", "identity": "医生", "turning_point": "公共卫生危机初期（2019-2020）", "action": "最早发出风险提醒后去世", "impact": "信息透明与早期预警机制成为公共核心议题", "wiki": "Li Wenliang"},
    {"period": "现代", "country": "智利", "name": "罗德里戈·罗哈斯", "name_en": "Rodrigo Rojas De Negri", "identity": "青年摄影者", "turning_point": "反独裁抗议（1986）", "action": "抗议中遭严重烧伤后死亡", "impact": "国际人权压力与国内反独裁动员上升", "wiki": "Rodrigo Rojas De Negri"},
    {"period": "现代", "country": "巴基斯坦", "name": "马拉拉·优素福扎伊", "name_en": "Malala Yousafzai", "identity": "女学生", "turning_point": "女童教育权全球议题（2012）", "action": "遭枪击后继续倡导受教育权", "impact": "教育公平与性别权利政策投入扩大", "wiki": "Malala Yousafzai"},
    {"period": "现代", "country": "苏丹", "name": "阿拉·萨拉赫", "name_en": "Alaa Salah", "identity": "大学生", "turning_point": "苏丹革命（2019）", "action": "以公开演说与影像成为抗议象征", "impact": "女性与青年政治主体性被显著放大", "wiki": "Alaa Salah"},
    {"period": "现代", "country": "埃及", "name": "哈立德·赛义德", "name_en": "Khaled Said", "identity": "普通青年", "turning_point": "埃及抗议浪潮前夜（2010）", "action": "羁押死亡案在网络广泛传播", "impact": "街头动员阈值降低并促成全国示威", "wiki": "Khaled Mohamed Saeed"},
    {"period": "现代", "country": "罗马尼亚", "name": "拉斯洛·托克什", "name_en": "Laszlo Tokes", "identity": "地方牧师", "turning_point": "罗马尼亚革命起点（1989）", "action": "被强制迁离引发市民守护与抗议扩散", "impact": "齐奥塞斯库政权迅速崩塌", "wiki": "L\u00e1szl\u00f3 T\u0151k\u00e9s"},
    {"period": "现代", "country": "荷兰/德国", "name": "马里纳斯·范德吕贝", "name_en": "Marinus van der Lubbe", "identity": "失业工人", "turning_point": "国会纵火案（1933）", "action": "案件后被迅速定罪处决", "impact": "纳粹借紧急状态法令系统摧毁公民自由", "wiki": "Marinus van der Lubbe"},
]

PERIOD_ORDER = {"古代": 0, "近代": 1, "现代": 2}


def load_site_config() -> dict:
    config = DEFAULT_SITE_CONFIG.copy()
    if CONFIG_PATH.exists():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for k in config:
                    v = raw.get(k)
                    if isinstance(v, str):
                        config[k] = v.strip()
        except Exception:
            pass
    else:
        CONFIG_PATH.write_text(
            json.dumps(config, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return config


def slug(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "entry"


def fetch_json(url: str):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "history-minor-figures-site/1.0"},
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, context=ctx, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, target: Path) -> bool:
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "history-minor-figures-site/1.0"},
        )
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            data = resp.read()
        target.write_bytes(data)
        return True
    except Exception:
        return False


def get_wiki_thumb(title: str) -> str | None:
    try:
        encoded = urllib.parse.quote(title, safe="")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
        data = fetch_json(url)
        thumb = data.get("thumbnail", {}).get("source")
        if thumb:
            return thumb
    except Exception:
        return None
    return None


def generate_story(entry: dict) -> str:
    return (
        f"{entry['name']}（{entry['identity']}）处在{entry['turning_point']}这一关键节点。"
        f"其核心行为是：{entry['action']}。"
        f"这一行动的历史后果是：{entry['impact']}，因此被视为“小人物撬动大历史”的典型案例。"
    )


def build_assets(entries: list[dict]) -> None:
    placeholder = IMG_DIR / "placeholder.png"
    if not placeholder.exists():
        download_file(
            "https://upload.wikimedia.org/wikipedia/commons/8/89/Portrait_Placeholder.png",
            placeholder,
        )
        if not placeholder.exists():
            placeholder.write_bytes(b"")

    for i, e in enumerate(entries, start=1):
        base = slug(e["name_en"])
        img_name = f"{i:03d}_{base}.jpg"
        img_path = IMG_DIR / img_name

        thumb_url = get_wiki_thumb(e.get("wiki", "")) if e.get("wiki") else None
        ok = False
        if thumb_url:
            ok = download_file(thumb_url, img_path)

        if not ok:
            img_name = f"{i:03d}_{base}.png"
            img_path = IMG_DIR / img_name
            if placeholder.exists() and placeholder.stat().st_size > 0:
                img_path.write_bytes(placeholder.read_bytes())
            else:
                # fallback from web if placeholder download failed
                download_file(
                    "https://upload.wikimedia.org/wikipedia/commons/6/65/No-Image-Placeholder.svg",
                    img_path,
                )

        e["image"] = f"assets/images/{img_name}"
        e["story"] = generate_story(e)


def write_markdown(entries: list[dict]) -> None:
    grouped = defaultdict(lambda: defaultdict(list))
    for e in entries:
        grouped[e["period"]][e["country"]].append(e)

    lines = [
        "# 历史拐点中的小人物（古代/近代/现代 + 国家分层）",
        "",
        f"- 条目总数：{len(entries)}",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- 说明：优先使用维基百科人物图；无可用图时使用在线占位图。",
        "",
    ]

    for period in sorted(grouped.keys(), key=lambda x: PERIOD_ORDER.get(x, 99)):
        lines.append(f"## {period}")
        lines.append("")
        for country in sorted(grouped[period].keys()):
            lines.append(f"### {country}")
            lines.append("")
            for e in grouped[period][country]:
                lines.append(f"#### {e['name']}（{e['identity']}）")
                lines.append("")
                lines.append(f"![{e['name']}]({e['image']})")
                lines.append("")
                lines.append(f"- 历史拐点：{e['turning_point']}")
                lines.append(f"- 具体事迹：{e['action']}")
                lines.append(f"- 影响：{e['impact']}")
                lines.append(f"- 史实叙事稿：{e['story']}")
                lines.append("")

    OUT_DOC.write_text("\n".join(lines), encoding="utf-8")


def build_head_scripts(config: dict) -> str:
    scripts: list[str] = []
    ga4_id = config.get("ga4_measurement_id", "")
    cf_token = config.get("cloudflare_beacon_token", "")

    if ga4_id:
        scripts.append(
            f"""  <script async src="https://www.googletagmanager.com/gtag/js?id={ga4_id}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag() {{ dataLayer.push(arguments); }}
    gtag('js', new Date());
    gtag('config', '{ga4_id}');
  </script>"""
        )

    if cf_token:
        beacon = json.dumps({"token": cf_token}, ensure_ascii=False)
        scripts.append(
            f"""  <script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{beacon}'></script>"""
        )

    return "\n".join(scripts)


def build_ad_block(config: dict) -> tuple[str, str]:
    client = config.get("adsense_client", "")
    slot = config.get("adsense_slot_top", "")
    if client and slot:
        block = f"""
    <section class="ad-wrap" aria-label="广告位">
      <div class="ad-label">Sponsored</div>
      <ins class="adsbygoogle"
           style="display:block"
           data-ad-client="{client}"
           data-ad-slot="{slot}"
           data-ad-format="auto"
           data-full-width-responsive="true"></ins>
    </section>
"""
        script = f"""
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}" crossorigin="anonymous"></script>
  <script>
    (adsbygoogle = window.adsbygoogle || []).push({{}});
  </script>
"""
        return block.rstrip(), script.rstrip()

    block = """
    <section class="ad-wrap ad-placeholder" aria-label="广告位占位">
      <div class="ad-label">广告位占位</div>
      <p>未配置 AdSense。填写 site_config.json 里的 adsense_client 与 adsense_slot_top 后重新生成页面。</p>
    </section>
"""
    return block.rstrip(), ""


def write_html(entries: list[dict], config: dict) -> None:
    periods = sorted({e["period"] for e in entries}, key=lambda x: PERIOD_ORDER.get(x, 99))
    countries = sorted({e["country"] for e in entries})
    head_scripts = build_head_scripts(config)
    ad_block, ad_script = build_ad_block(config)

    cards = []
    for e in entries:
        cards.append(
            f"""
      <article class=\"card\" data-period=\"{e['period']}\" data-country=\"{e['country']}\">
        <img loading=\"lazy\" src=\"{e['image']}\" alt=\"{e['name']}\" />
        <div class=\"meta\">{e['period']} · {e['country']}</div>
        <h3>{e['name']}</h3>
        <p class=\"idn\">{e['identity']}</p>
        <p><strong>拐点：</strong>{e['turning_point']}</p>
        <p><strong>事迹：</strong>{e['action']}</p>
        <p><strong>影响：</strong>{e['impact']}</p>
        <p class=\"story\">{e['story']}</p>
      </article>
""".rstrip()
        )

    period_opts = "\n".join([f"<option value=\"{p}\">{p}</option>" for p in periods])
    country_opts = "\n".join([f"<option value=\"{c}\">{c}</option>" for c in countries])

    html = f"""<!doctype html>
<html lang=\"zh-CN\">
<head>
  <meta charset=\"UTF-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>历史拐点中的小人物</title>
{head_scripts}
  <style>
    :root {{
      --bg: #f6f3ea;
      --ink: #1f2d2f;
      --muted: #5d6c70;
      --card: #fffaf1;
      --line: #d7ceb8;
      --accent: #b24a2f;
      --accent-2: #1e6f5c;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at 10% 0%, #eadfca 0%, transparent 30%),
        radial-gradient(circle at 90% 100%, #d8e7dc 0%, transparent 25%),
        var(--bg);
      font-family: "Source Han Serif SC", "Noto Serif SC", serif;
    }}
    .wrap {{ max-width: 1280px; margin: 0 auto; padding: 20px 16px 50px; }}
    .hero {{
      border: 1px solid var(--line);
      background: linear-gradient(135deg, #fff7ea, #f1efe9);
      padding: 20px;
      border-radius: 16px;
      box-shadow: 0 10px 28px rgba(20, 20, 20, 0.08);
    }}
    h1 {{ margin: 0; font-size: clamp(28px, 4vw, 44px); letter-spacing: 0.5px; }}
    .sub {{ margin-top: 10px; color: var(--muted); line-height: 1.7; }}
    .filters {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 16px; }}
    select, button {{
      border: 1px solid var(--line);
      background: #fff;
      padding: 10px 12px;
      border-radius: 10px;
      color: var(--ink);
      font-size: 14px;
      cursor: pointer;
    }}
    button {{ background: var(--accent-2); color: #fff; border-color: var(--accent-2); }}
    .stats {{ margin-top: 10px; color: var(--muted); font-size: 14px; }}
    .ad-wrap {{
      margin-top: 12px;
      border: 1px dashed #c8b899;
      background: #fff;
      border-radius: 12px;
      padding: 12px;
    }}
    .ad-label {{
      font-size: 12px;
      color: #8a7c61;
      margin-bottom: 8px;
      text-transform: uppercase;
      letter-spacing: 0.6px;
    }}
    .ad-placeholder p {{ margin: 0; color: var(--muted); font-size: 13px; }}
    .grid {{
      margin-top: 22px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 14px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 6px 16px rgba(23, 36, 41, 0.08);
    }}
    .card img {{ width: 100%; height: 220px; object-fit: cover; background: #ece7dc; }}
    .card h3 {{ margin: 8px 14px 0; font-size: 22px; }}
    .meta {{ margin: 10px 14px 0; color: var(--accent); font-size: 13px; }}
    .idn {{ margin: 4px 14px 8px; color: var(--muted); font-size: 14px; }}
    .card p {{ margin: 0 14px 10px; line-height: 1.65; font-size: 14px; }}
    .story {{ border-top: 1px dashed var(--line); padding-top: 10px; }}
    footer {{ margin-top: 24px; color: var(--muted); font-size: 13px; }}
    @media (max-width: 700px) {{
      .card img {{ height: 190px; }}
    }}
  </style>
</head>
<body>
  <main class=\"wrap\">
    <section class=\"hero\">
      <h1>历史拐点中的小人物</h1>
      <p class=\"sub\">按“古代 / 近代 / 现代”与国家分层整理。每条含身份、拐点、事迹、影响与可直接引用的叙事稿，并附在线获取的配图。</p>
      <div class=\"filters\">
        <select id=\"period\">
          <option value=\"\">全部时代</option>
          {period_opts}
        </select>
        <select id=\"country\">
          <option value=\"\">全部国家/地区</option>
          {country_opts}
        </select>
        <button id=\"reset\">重置筛选</button>
      </div>
      <div class=\"stats\" id=\"stats\">共 {len(entries)} 条</div>
{ad_block}
    </section>

    <section class=\"grid\" id=\"grid\">
{chr(10).join(cards)}
    </section>

    <footer>
      文档文件：历史拐点小人物_分层整理.md ｜ 网页文件：index.html
    </footer>
  </main>

  <script>
    const period = document.getElementById('period');
    const country = document.getElementById('country');
    const reset = document.getElementById('reset');
    const cards = [...document.querySelectorAll('.card')];
    const stats = document.getElementById('stats');

    function applyFilters() {{
      const p = period.value;
      const c = country.value;
      let visible = 0;
      cards.forEach(card => {{
        const okP = !p || card.dataset.period === p;
        const okC = !c || card.dataset.country === c;
        const show = okP && okC;
        card.style.display = show ? '' : 'none';
        if (show) visible += 1;
      }});
      stats.textContent = `共 ${{visible}} 条（总计 {len(entries)} 条）`;
    }}

    period.addEventListener('change', applyFilters);
    country.addEventListener('change', applyFilters);
    reset.addEventListener('click', () => {{
      period.value = '';
      country.value = '';
      applyFilters();
    }});
  </script>
{ad_script}
</body>
</html>
"""

    OUT_HTML.write_text(html, encoding="utf-8")


def main() -> None:
    entries = sorted(ENTRIES, key=lambda x: (PERIOD_ORDER.get(x["period"], 99), x["country"], x["name"]))
    config = load_site_config()
    build_assets(entries)
    write_markdown(entries)
    write_html(entries, config)
    print(f"Done. entries={len(entries)}")
    print(f"Markdown: {OUT_DOC}")
    print(f"HTML: {OUT_HTML}")
    print(f"Config: {CONFIG_PATH}")


if __name__ == "__main__":
    main()
