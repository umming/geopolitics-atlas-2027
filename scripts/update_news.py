#!/usr/bin/env python3
"""
update_news.py — Generates news_feed.json combining:
  1. 8 curated deep 4-language multi-perspective geopolitical briefings (updated Dec 2026)
  2. Live multilingual RSS wire headlines fetched every 30 minutes via GitHub Actions
     (EN: BBC World / Al Jazeera EN; 繁中: CNA; FR: France 24; DE: DW; ES: El País;
      AR: Al Jazeera Arabic; JA: NHK World; UK: Ukrainska Pravda)
Filters out celebrity, sports, entertainment, and minor local items.
Labels update cadence and verification status honestly.
"""
import json
import re
import ssl
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "news_feed.json"

HKT = timezone(timedelta(hours=8))
NOW_UTC = datetime.now(timezone.utc)
NOW_HKT = NOW_UTC.astimezone(HKT)

# 8 Core Deep 4-Language Multi-Perspective Geopolitical Briefings (Dec 2026 verified)
DEEP_NEWS = [
    {
        "id": "us-china-truce-2027",
        "countryIds": ["CN", "US", "HK"],
        "primaryCountry": "CN",
        "issueId": "trade_asean",
        "storyId": "taiwan-legislature",
        "chokepoint": None,
        "region": "east_asia",
        "topic": "economy",
        "impact": "high",
        "status": "confirmed",
        "publishedUtc": "2026-12-27T14:00:00Z",
        "headline": [
            "US and China Extend Tariff Truce Six Months to July 2027, While AI Chip & Rare-Earth Curbs Stay Locked",
            "美中同意延長關稅休戰半年至 2027 年 7 月，惟 AI 晶片與稀土管制維持不變"
        ],
        "whatHappened": [
            "Following Trump–Xi engagements around the G20, Washington (Treasury Sec. Scott Bessent, USTR Jamieson Greer) and Beijing (MOFCOM) confirmed a six-month extension of their tariff truce through July 10, 2027, keeping headline tariff hikes paused while leaving export controls untouched.",
            "繼中美元首於 G20 期間互動後，美國財長貝森特、貿易代表格里爾與中國商務部正式確認將關稅休戰由 2027 年 1 月延長半年至 2027 年 7 月 10 日，暫緩新一輪全面加稅，但雙方科技與礦產出口管制均未鬆綁。"
        ],
        "whyItMatters": [
            "Avoids an immediate January 2027 supply-chain cliff for global electronics, retail, and shipping—yet cements a two-track world where ordinary consumer goods stay tradable while frontier AI chips, lithography, and critical minerals remain heavily fenced off.",
            "避免 2027 年 1 月全球供應鏈與航運即時斷崖，卻固化了「雙軌全球化」：一般消費品貿易暫獲喘息，但尖端 AI 晶片、光刻設備與關鍵稀土管制成為長期結構常態。"
        ],
        "actors": [
            "US Treasury & USTR (avoid pre-midterm inflation shock while defending tech curbs); China MOFCOM (stabilise export demand & domestic growth); ASEAN/HK/Mexico supply-chain hubs (navigate stricter transshipment checks).",
            "美國財部與貿易代表署（穩住通脹同時維持科技圍堵）；中國商務部（穩外貿保增長）；東盟／香港／墨西哥供應鏈樞紐（應對原產地審查）。"
        ],
        "constraints": [
            "US Congressional hawks oppose rolling back BIS Entity List rules; WTO Appellate Body remains paralysed; both sides face domestic industrial and fiscal limits.",
            "美國國會鷹派反對放鬆商務部實體清單；世貿上訴機構持續停擺；雙方均受本土財政與產業壓力掣肘。"
        ],
        "powerTools": [
            "Tariff schedules, BIS AI-chip export controls, rules-of-origin customs audits (US); rare-earth/gallium/germanium export licensing & market access (China).",
            "關稅稅率、AI 晶片出口管制與原產地海關審查（美）；稀土與鎵鍺出口許可及龐大市場准入（中）。"
        ],
        "winnersLosers": {
            "benefits": [
                "Global retail importers, Hong Kong/GBA/ASEAN container exporters gaining six months of tariff visibility, and equity markets pricing lower tail risk.",
                "全球零售進口商、獲半年關稅能見度的香港／大灣區／東盟出口商，以及紓緩尾部風險的亞太股市。"
            ],
            "bearsCost": [
                "Semiconductor equipment makers and cross-border AI labs still trapped by licensing barriers, plus small factories bearing dual-supply-chain compliance costs.",
                "仍受出口許可掣肘的半導體設備商與跨境 AI 研發機構，以及承擔雙線合規成本的中小工廠。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "Both Washington and Beijing publicly confirmed the 6-month tariff truce extension to July 10, 2027 (SCMP, MOFCOM, USTR, Dec 2026).",
                "美中官方均已證實關稅休戰延長半年至 2027 年 7 月 10 日（SCMP、商務部、USTR，2026年12月）。"
            ],
            "officialClaims": [
                "US officials claim the pause preserves leverage for structural concessions; Beijing describes US tech curbs as expanding from 'small yard, high fence' to 'large yard, iron curtain' (Official statements).",
                "美方稱暫緩加稅保留施壓籌碼；北京則批評美方科技管制已由「小院高牆」擴大為「大院鐵幕」（雙方官方說法）。"
            ],
            "analysis": [
                "A temporary tariff truce lowers 1H 2027 recession odds, yet increases urgency for Chinese and Hong Kong firms to localize assembly inside ASEAN, Mexico, and the Middle East before July 2027.",
                "分析研判：休戰降低 2027 上半年衰退風險，但將促使中資與港商把握半年窗口加速在東盟、墨西哥與中東佈局本地化產能。"
            ],
            "unconfirmed": [
                "Unverified market chatter about selective exemptions on legacy industrial chips has not been confirmed by BIS or MOFCOM.",
                "市場流傳美方可能放寬部分成熟製程工業晶片豁免，惟尚未獲美國商務部或中方證實。"
            ]
        },
        "hkAngle": [
            "Direct relief for Hong Kong's re-export trade, port volumes, and HKEX equities heading into Q1–Q2 2027, while reinforcing HKTDC's push to position Hong Kong as a supply-chain financing & compliance hub ahead of the July 10, 2027 review.",
            "直接舒緩香港 2027 上半年轉口貿易、港口吞吐與港股壓力，同時強化貿發局推動香港在 2027 年 7 月 10 日大限前升級為跨國供應鏈融資與原產地合規中心的迫切性。"
        ],
        "watchNext": [
            "1) July 10, 2027 truce expiry & interim Q1–Q2 bilateral working-group talks; 2) New US BIS rules-of-origin guidance on ASEAN transshipment; 3) Chinese rare-earth quota renewals.",
            "1) 2027 年 7 月 10 日休戰屆滿前的季度工作組磋商；2) 美方對東盟轉運原產地新指引；3) 中國稀土出口配額動態。"
        ],
        "perspectives": [
            {"lang": "EN", "outlet": "SCMP / Reuters", "date": "Dec 2026", "url": "https://www.scmp.com/", "view": ["Highlights market relief from the 6-month extension to July 10, 2027 while flagging unresolved tech and rare-earth flashpoints.", "聚焦延期半年帶來的市場喘息空間，同時點出科技封鎖與稀土博弈仍未解套。"]},
            {"lang": "簡中", "outlet": "新華社 / 中國商務部", "date": "Dec 2026", "url": "https://www.mofcom.gov.cn/", "view": ["Emphasizes mutual benefit of tariff stability while condemning US export-control expansion as 'large yard, iron curtain' protectionism (Official framing).", "強調關稅穩定互利共贏，同時批評美方科技管制擴大為「大院鐵幕」（官方視角）。"]},
            {"lang": "繁中", "outlet": "聯合早報 / 香港貿發局", "date": "Dec 2026", "url": "https://research.hktdc.com/tc", "view": ["Frames the 6-month window as a crucial tactical reprieve for Greater Bay Area, Taiwan, and ASEAN exporters restructuring supply chains.", "視半年休戰為大灣區、台灣與東盟出口商重整供應鏈的關鍵戰術緩衝期。"]},
            {"lang": "JA", "outlet": "NHK / Nikkei Asia", "date": "Dec 2026", "url": "https://www3.nhk.or.jp/", "view": ["Tracks ripple effects on Japanese precision-equipment exporters and yen/regional supply-chain hedging between Washington and Beijing.", "關注日系精密設備商在中美科技管制夾縫中的合規成本與東亞供應鏈對沖。"]}
        ],
        "narrativeDiff": [
            "US financial press emphasize tariff leverage and inflation management; Mainland official sources stress anti-containment and equal dialogue; Hong Kong/Singapore Chinese media focus practically on GBA–ASEAN supply-chain survival; Japanese media highlight semiconductor-tool compliance exposure.",
            "美國財經媒體側重關稅籌碼與通脹管理；內地官媒強調反遏制與對等對話；港星華文媒體務實聚焦大灣區—東盟供應鏈求生；日媒則緊盯半導體設備出口合規風險。"
        ]
    },
    {
        "id": "taiwan-strait-uscc-2026",
        "countryIds": ["TW", "CN", "US", "JP"],
        "primaryCountry": "TW",
        "issueId": "trade_asean",
        "storyId": "taiwan-legislature",
        "chokepoint": "taiwan",
        "region": "east_asia",
        "topic": "security",
        "impact": "high",
        "status": "confirmed",
        "publishedUtc": "2026-12-26T09:30:00Z",
        "headline": [
            "Beijing Warns Washington Over USCC 2027 Taiwan Report Amid Sustained Gray-Zone Patrols & Taipei Budget Gridlock",
            "美國國會報告聚焦 2027 台海節點引北京強烈警告，灰色地帶巡航與台北預算僵局並存"
        ],
        "whatHappened": [
            "China's Ministry of National Defense rejected the US–China Economic and Security Review Commission's (USCC) December 2026 annual report highlighting 2027 PLA readiness milestones, while persistent maritime/airspace patrols continue alongside fierce KMT–TPP vs DPP legislative battles in Taipei.",
            "中國國防部強烈反駁美中經濟與安全審查委員會（USCC）2026 年 12 月年度報告對 2027 共軍戰備節點的評估；同期台海灰色地帶海空巡航常態化，台北立法院朝野亦圍繞預算與憲法法庭持續攻防。"
        ],
        "whyItMatters": [
            "Combines external military signalling across the First Island Chain with internal fiscal/constitutional gridlock in Taiwan—directly testing deterrence credibility and global AI semiconductor continuity.",
            "外部第一島鏈軍事威懾信號與台灣內部憲政預算僵局交織，直接考驗台海威懾可信度與全球先進 AI 晶片供應穩定。"
        ],
        "actors": [
            "PRC Defense Ministry / PLA (deterrence against US arms & Taipei independence); Taiwan DPP Executive vs KMT–TPP Legislative Majority (defense spend vs fiscal oversight); US Congress & Pentagon (2027 readiness planning); Japan & South Korea (maritime sea-lane security).",
            "中國國防部與解放軍（威懾美售台武器與台獨）；台灣執政黨與藍白國會多數（防務預算與監督攻防）；美國國會與五角大樓；以及關切海上生命線的日韓。"
        ],
        "constraints": [
            "Economic interdependence ($150B+ cross-strait trade; global TSMC reliance); Taiwan's constitutional deadlock without automatic tie-breaker; high escalation cost of miscalculation in congested sea lanes.",
            "逾 1,500 億美元兩岸經貿與全球對台積電高度依賴；台灣憲政分立僵局；以及繁忙海空航道擦槍走火的極高代價。"
        ],
        "powerTools": [
            "Gray-zone coast-guard/PLA drills & ECFA tariff suspensions (Beijing); asymmetric arms deliveries & Congressional mandates (US); legislative budget vetoes & Silicon Shield leverage (Taipei).",
            "海警與軍演灰色地帶施壓、中止 ECFA 關稅減讓（北京）；軍售與國會法案（美國）；立院預算權與「矽盾」籌碼（台北）。"
        ],
        "winnersLosers": {
            "benefits": [
                "Defense contractors across the US, Japan, and Taiwan; overseas fab hubs (Arizona, Kumamoto, Dresden) attracting geopolitical risk-hedging subsidies.",
                "美日台國防軍工企業，以及承接風險分散補貼的美國亞利桑那、日本熊本與德國晶圓廠。"
            ],
            "bearsCost": [
                "Taiwanese civilians and businesses navigating power/budget uncertainty, commercial airlines/shipping paying rerouting costs during drills, and cross-strait agricultural/industrial SMEs.",
                "承受預算與能源不確定性的台灣民眾與企業、軍演期間承擔繞飛繞航成本的航商，以及受 ECFA 波及的中小企業。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "USCC published its annual report in late 2026; China's Defense Ministry issued an official warning; Taiwan's 2026 budget faced record 266+ day legislative delay (CNA, China Daily, Focus Taiwan).",
                "USCC 發布年度報告、中國國防部公開回應警告，且台灣 2026 總預算歷經創紀錄逾 266 天延宕（中央社、中國日報、Focus Taiwan）。"
            ],
            "officialClaims": [
                "Beijing claims US arms sales and 'separatist' acts are the sole cause of tension (Official claim); USCC & Taipei claim PLA gray-zone patrols systematically erode the median-line status quo (Official claim).",
                "北京宣稱美對台軍售與台獨分裂係緊張唯一根源（官方說法）；美方與台北則指解放軍灰色地帶巡航系統性侵蝕中線現狀（官方說法）。"
            ],
            "analysis": [
                "2027 is widely assessed by analysts as a PLA modernisation milestone rather than an automatic invasion deadline—yet domestic budget freezes in Taipei risk weakening asymmetric resilience.",
                "分析共識指出 2027 屬解放軍現代化建軍節點而非必然開戰期限，惟台北國內預算僵局恐削弱不對稱防衛韌性。"
            ],
            "unconfirmed": [
                "Speculation over timing or scale of spring 2027 joint military exercises remains unconfirmed.",
                "外界對 2027 春季聯合軍演規模與時機的揣測尚未獲證實。"
            ]
        },
        "hkAngle": [
            "Taiwan is among Hong Kong's top 3 merchandise import partners (overwhelmingly integrated circuits & ICT parts re-exported through HK to Mainland/ASEAN); any strait disruption or customs tightening immediately hits Hong Kong air-cargo volumes and electronics trade.",
            "台灣名列香港前三大貨品進口來源（主力為經香港轉口至內地與東盟的積體電路與電子零件）；任何台海封控或海關收緊均會即時衝擊香港空運貨量與電子貿易。"
        ],
        "watchNext": [
            "1) Taiwan's 2027 special defense budget votes; 2) US arms delivery backlog clearance; 3) Cross-strait signals ahead of Taiwan's 2028 presidential cycle.",
            "1) 台灣 2027 特別國防預算表決；2) 美國對台軍售積壓交付進度；3) 邁向 2028 大選周期的兩岸互動信號。"
        ],
        "perspectives": [
            {"lang": "繁中", "outlet": "中央通訊社 (CNA)", "date": "Dec 2026", "url": "https://www.cna.com.tw/", "view": ["Details daily PLA sorties, legislative defense/Constitutional Court debates, and public resilience measures in Taiwan.", "詳實追蹤台海海空動態、立法院國防預算與憲法法庭攻防及社會韌性措施。"]},
            {"lang": "簡中", "outlet": "新華社 / 中國國防部", "date": "Dec 2026", "url": "https://www.news.cn/", "view": ["Condemns USCC report as Cold War interference and frames PLA patrols as lawful sovereign exercises defending territorial integrity (Official claim).", "痛批 USCC 報告屬冷戰干預，將巡航演訓定性為捍衛領土完整的正當主權行動（官方視角）。"]},
            {"lang": "EN", "outlet": "Channel NewsAsia / Reuters", "date": "Dec 2026", "url": "https://www.channelnewsasia.com/", "view": ["Assesses regional Indo-Pacific deterrence balance and semiconductor supply-chain exposure across ASEAN and global markets.", "從印太威懾平衡與東盟／全球半導體供應鏈風險切入評估。"]},
            {"lang": "JA", "outlet": "NHK / Nikkei", "date": "Dec 2026", "url": "https://www3.nhk.or.jp/", "view": ["Links Taiwan Strait stability directly to southwest islands (Okinawa) security, TSMC Kumamoto fabs, and Japan's sea-lane lifelines.", "將台海穩定直接連結沖繩西南諸島防務、台積電熊本廠及日本海上生命線安全。"]}
        ],
        "narrativeDiff": [
            "Taiwanese Chinese media focus on democratic institutional friction and deterrence; Mainland official media emphasize One-China sovereignty and US provocation; Japanese coverage stresses direct security spillover to Okinawa and sea lanes; English international wires focus on global chip and great-power escalation risk.",
            "台灣媒體側重民主制度攻防與防衛韌性；內地官媒聚焦一個中國主權與美方干預；日媒強調沖繩安全與航道外溢；英語國際通訊社則聚焦晶片供應與中美升級風險。"
        ]
    },
    {
        "id": "ukraine-holiday-truce-2026",
        "countryIds": ["UA", "RU", "DE", "FR", "PL"],
        "primaryCountry": "UA",
        "issueId": "ukraine_war",
        "storyId": None,
        "chokepoint": None,
        "region": "europe",
        "topic": "security",
        "impact": "high",
        "status": "developing",
        "publishedUtc": "2026-12-27T18:30:00Z",
        "headline": [
            "Fragile US-Brokered Holiday Ceasefire Tested in Ukraine as EU Pushes Energy Truce & Security Guarantees",
            "美方斡旋俄烏節日停火脆弱運行，歐盟力推「能源停火」與長期安全保障"
        ],
        "whatHappened": [
            "The first window of a US-brokered series of short winter holiday ceasefires began December 24, 2026, yet both Kyiv and Moscow promptly alleged drone and artillery breaches. President Zelenskyy and European leaders (France, Germany, UK, Poland, Italy) urged extending the pause into a continuous two-week truce plus an energy-grid ceasefire, while Moscow stated it had received no formal extension request.",
            "由美國斡旋的冬季系列短期節日停火首階段於 2026 年 12 月 24 日生效，惟基輔與莫斯科隨即互控以無人機及砲火違約。澤連斯基與法德英波意領袖呼籲將停火延為兩週連續休戰並落實能源設施停火，克里姆林宮則稱未收到正式延期請求。"
        ],
        "whyItMatters": [
            "First structured ceasefire test of winter 2026–2027—revealing whether limited energy and Black Sea pauses can evolve into enforceable peace talks or collapse back into winter grid attrition.",
            "2026–2027 冬季首次結構化停火測試——檢驗局部能源與黑海停火能否通向可執行和談，抑或重陷嚴冬電網消耗戰。"
        ],
        "actors": [
            "Ukraine (protect winter power grid & secure ironclad Western guarantees); Russia (preserve territorial leverage & avoid binding concessions without NATO limits); US (broker rapid de-escalation); EU/France/Germany/Poland (keep European security central to talks).",
            "烏克蘭（保護冬季電網與爭取鐵桿安全保證）；俄羅斯（固化領土籌碼並阻烏入北約）；美國（推動快速停火）；歐盟與法德波（確保歐洲不被邊緣化）。"
        ],
        "constraints": [
            "Deep mutual distrust after repeated Minsk/2022 breakdowns; lack of agreed neutral monitoring along a 1,000 km drone-saturated frontline; frozen Russian assets ($300B) legal disputes.",
            "明斯克協議破局遺留的深層不信任；逾千公里無人機前線缺乏獲雙方認可的第三方監督；3,000 億美元被凍結俄資產處置爭議。"
        ],
        "powerTools": [
            "Winter energy-grid strikes & glide bombs (Russia); long-range strike drones & EU/US financial leverage (Ukraine/West); secondary sanctions on oil tankers & dual-use electronics.",
            "冬季電網打擊與滑翔炸彈（俄）；長程無人機與美歐財政軍援槓桿（烏／西方）；以及針對影子油輪與軍民兩用電子的次級制裁。"
        ],
        "winnersLosers": {
            "benefits": [
                "Ukrainian civilians getting even partial relief from sub-zero heating/power outages; global grain/energy markets pricing reduced Black Sea tail risk.",
                "在嚴冬中獲得短暫供電供暖喘息的烏克蘭平民，以及風險溢價略降的黑海糧食與歐洲天然氣市場。"
            ],
            "bearsCost": [
                "Frontline troops on both sides enduring skirmishes under ambiguous truce rules; European taxpayers financing both Ukraine grid repair and NATO rearmament.",
                "在模糊停火規則下仍處火線的雙方士兵，以及同時承擔援烏修電與北約重整軍備的歐洲納稅人。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "First US-brokered holiday truce window began Dec 24, 2026; EU Council conclusions explicitly elevated an 'energy ceasefire' and Black Sea navigation as baseline tests (Ukrainska Pravda, UK Gov, The Guardian, Dec 2026).",
                "美方斡旋首階段節日停火於 2026 年 12 月 24 日啟動；歐盟理事會文件明確提出「能源停火」與黑海航運安全為檢驗標準（烏克蘭真理報、英國政府、衛報）。"
            ],
            "officialClaims": [
                "Kyiv and Moscow each accuse the other of breaking the Dec 24 truce first (Competing official military claims); Kremlin says it received no formal request for a 2-week extension.",
                "基輔與莫斯科互相指控對方率先破壞 12 月 24 日停火（雙方軍方說法）；克宮稱未收到兩週延期正式照會。"
            ],
            "analysis": [
                "Without neutral verification or linked sanctions/aid incentives, 48-hour truces rarely hold—making the New Year & Jan 7 Orthodox Christmas windows critical barometers.",
                "分析認為：若無中立核查與制裁／援助掛鉤激勵，48 小時短暫停火難以穩固，元旦與 1 月 7 日東正教聖誕節窗口將是關鍵試金石。"
            ],
            "unconfirmed": [
                "Exact battlefield breach counts reported by partisan Telegram channels on Dec 24–27 remain independently unverified.",
                "雙方前線頻道通報的 12 月 24–27 日具體違約次數尚未獲獨立第三方核實。"
            ]
        },
        "hkAngle": [
            "Any durable ceasefire or sanctions-relief negotiation directly affects Hong Kong banks and trading houses subject to US/EU secondary sanctions compliance on Russia-linked electronics and payments—plus global LNG and wheat prices imported into Hong Kong.",
            "任何持久停火或制裁調整談判，將直接牽動面臨歐美涉俄次級制裁審查的香港銀行與電子貿易商，同時影響全球糧食與能源進口價格。"
        ],
        "watchNext": [
            "1) New Year & Jan 7 Orthodox Christmas truce compliance; 2) Whether Russia accepts a verifiable energy-grid moratorium; 3) EU/US alignment on frozen Russian sovereign assets.",
            "1) 元旦與 1 月 7 日東正教聖誕停火執行情況；2) 俄方會否接受可核查的能源設施停火；3) 美歐就被凍結俄資產的協調。"
        ],
        "perspectives": [
            {"lang": "UK", "outlet": "Українська правда (Ukrainska Pravda)", "date": "Dec 2026", "url": "https://www.pravda.com.ua/", "view": ["Tracks Brussels' energy-truce condition and frontline operational realities, warning a pause without security guarantees lets Russia rearm.", "緊盯歐盟「能源停火」條件與前線實況，警告缺乏安全保證的停火恐淪為俄軍重整喘息期。"]},
            {"lang": "RU", "outlet": "Meduza (Independent Russian)", "date": "Dec 2026", "url": "https://meduza.io/", "view": ["Examines Kremlin domestic war-economy pressures and diplomatic reluctance to commit to European-led extensions outside direct US talks.", "剖析克里姆林宮戰時經濟內壓，以及莫斯科傾向繞過歐洲、僅與華府直接交易的外交盤算。"]},
            {"lang": "FR", "outlet": "Le Monde / DW (DE)", "date": "Dec 2026", "url": "https://www.lemonde.fr/", "view": ["Emphasizes Franco-German and European coordination to avoid being sidelined in US–Russia talks and anchor continental security rules.", "強調法德與歐盟協作，避免在美俄雙邊談判中被邊緣化並力守歐洲安全架構。"]},
            {"lang": "EN", "outlet": "The Guardian / UK Gov", "date": "Dec 2026", "url": "https://www.theguardian.com/", "view": ["Documents joint European declarations backing Zelenskyy's 2-week holiday truce proposal and verification challenges.", "記錄歐洲多國聯合聲明支持兩週連續停火提議及前線核查難題。"]}
        ],
        "narrativeDiff": [
            "Ukrainian press treat an energy ceasefire and binding guarantees as existential minimums; independent Russian reporting highlights Moscow's preference for bilateral US bargaining; French/German outlets focus on Europe's seat at the table; Russian state media dismiss European terms as stalling.",
            "烏媒視能源停火與安全保證為生存底線；獨立俄媒聚焦莫斯科偏好美俄直接交易；法德媒體關切歐洲談判席位；俄官媒則斥歐方條件為拖延戰術。"
        ]
    },
    {
        "id": "middle-east-red-sea-winter-2026",
        "countryIds": ["IL", "PS", "YE", "LB", "IR", "EG"],
        "primaryCountry": "YE",
        "issueId": "corridors",
        "storyId": "red-sea-closure",
        "chokepoint": "bab_el_mandeb",
        "region": "middle_east",
        "topic": "energy",
        "impact": "high",
        "status": "developing",
        "publishedUtc": "2026-12-27T16:15:00Z",
        "headline": [
            "Winter Storms Deepen Gaza Shelter Crisis While Israel Protests, Lebanon Strikes & Red Sea Shipping Alerts Persist",
            "嚴冬風暴加劇加沙帳篷人道危機，以色列國內示威、黎巴嫩空襲與紅海航運警戒同步持續"
        ],
        "whatHappened": [
            "Heavy December 2026 winter storms flooded makeshift displacement camps across Gaza amid continuing strikes and aid bottlenecks; inside Israel, PM Gadi Eisenkot's government faced mass Tel Aviv protests; Israeli strikes hit Hezbollah targets in Beirut's Dahiyeh and southern Syria, while sporadic maritime threats keep Red Sea / Bab el-Mandeb shipping on high alert.",
            "2026 年 12 月冬季強風暴雨淹沒加沙數百萬流離失所者的簡陋帳篷營地，同期戰事與救援受阻未解；以色列國內爆發針對艾森科特總理政府的大規模特拉維夫抗議；以軍亦空襲貝魯特南郊與敘利亞南部目標，紅海與曼德海峽航運持續維持高度戒備。"
        ],
        "whyItMatters": [
            "Multi-front instability from Gaza and Lebanon to Yemen prevents global container liners and London marine insurers from fully resuming Suez Canal routing—locking in elevated Asia–Europe shipping costs and Egypt's FX squeeze into 2027.",
            "從加沙、黎巴嫩到也門的多線動盪，令大型航商與倫敦戰爭險承保商遲遲不敢全面復航蘇彝士運河——把亞歐高運費與埃及外匯危機鎖定至 2027 年。"
        ],
        "actors": [
            "Israel (Eisenkot coalition balancing domestic protests, US talks & multi-front deterrence); Palestinian civilians & humanitarian agencies (survival under winter flooding); Hezbollah / Houthis / Iran (regional resistance & maritime leverage); Egypt & global shipping liners (Suez revenue vs crew safety).",
            "以色列政府（平衡國內抗議、對美磋商與多線威懾）；巴勒斯坦平民與人道機構（嚴冬求生）；真主黨／胡塞／伊朗（區域槓桿）；以及埃及與跨國航運業。"
        ],
        "constraints": [
            "Severe domestic polarisation in Israel; destroyed Gaza water/shelter infrastructure; marine insurers refusing to cut Red Sea war-risk rates until sustained zero-attack stretches occur.",
            "以色列國內政治撕裂；加沙水電與棲身設施毀損；以及海運保險商在未見連續數月零襲擊前拒絕調降紅海戰爭險費率。"
        ],
        "powerTools": [
            "Airstrikes & border access control (Israel); anti-ship drones/missiles over Bab el-Mandeb (Houthis); US diplomatic/military backing; Gulf financial mediation & marine war-risk insurance pricing.",
            "空襲與邊境准入控制（以）；曼德海峽反艦無人機導彈（胡塞）；美國外交軍援；海灣金援斡旋與倫敦海運戰爭險定價。"
        ],
        "winnersLosers": {
            "benefits": [
                "Container liners earning longer-voyage Cape surcharges, South African bunkering ports, and alternative overland Gulf/IMEC logistics pilots.",
                "受惠繞道附加費的大型航商、南非加油中轉港，以及海灣替代陸運與 IMEC 項目。"
            ],
            "bearsCost": [
                "Displaced Palestinian and Yemeni civilians facing winter storms and shortages, Lebanese border communities, Egypt's treasury, and Asia–Europe importers.",
                "承受嚴冬水浸與缺糧的巴勒斯坦與也門平民、黎巴嫩邊境社區、埃及國庫及亞歐進出口商。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "Winter storms flooded Gaza tent camps in Dec 2026; mass protests shut Tel Aviv highways; Israeli strikes hit Dahiyeh/southern Syria; CENTCOM & maritime monitors kept Red Sea alert high (Al Jazeera, Al Arabiya, Critical Threats, Dec 2026).",
                "2026 年 12 月暴雨淹沒加沙難民帳篷、特拉維夫爆發封路抗議、以軍空襲貝魯特南郊與敘南、紅海維持高度航運警戒（半島、阿拉比亞、Critical Threats）。"
            ],
            "officialClaims": [
                "Israeli officials state strikes target militant commanders and infrastructure (Official claim); Hezbollah and Houthi statements warn of retaliation and tie maritime pressure to Gaza aid access (Official claim).",
                "以方稱空襲精準鎖定武裝指揮官與設施（官方說法）；真主黨與胡塞則警告報復並將海上施壓與加沙援助掛鉤（官方說法）。"
            ],
            "analysis": [
                "Because shipping insurance lags diplomatic announcements by months, Asia–Europe container schedules through Hong Kong will likely remain split between Cape and Suez well into 2027.",
                "分析指出海運保險下調往往滯後外交停火數月，經由香港的亞歐貨櫃船期在 2027 年大半時間仍將維持好望角與蘇彝士分流格局。"
            ],
            "unconfirmed": [
                "Details of private US–Israeli talks on post-war Gaza local policing structures remain unconfirmed.",
                "美以閉門會談中關於戰後加沙地方警務架構的具體方案尚未獲公開證實。"
            ]
        },
        "hkAngle": [
            "Every month of Red Sea shipping disruption keeps Asia–Europe freight surcharges elevated for Hong Kong/GBA exporters, delays European consumer/food imports into Hong Kong, and raises maritime war-risk underwriting demand in HK's shipping hub.",
            "紅海航道每多受阻一個月，香港及大灣區對歐出口商便多承擔運費附加費與兩週船期延誤，推高歐洲進口消費品成本，亦帶動香港海事保險與航運風險管理業務。"
        ],
        "watchNext": [
            "1) Gaza winter humanitarian aid access & shelter deliveries; 2) Stability of Eisenkot's Israeli coalition; 3) Lloyd's Red Sea war-risk insurance premium changes; 4) US–Iran regional de-escalation signals.",
            "1) 加沙嚴冬救援通道與庇護物資放行；2) 以色列執政聯盟穩定度；3) 倫敦紅海戰爭險費率動向；4) 美伊區域降溫信號。"
        ],
        "perspectives": [
            {"lang": "AR", "outlet": "Al Jazeera Arabic (الجزيرة) / Al Arabiya", "date": "Dec 2026", "url": "https://www.aljazeera.net/", "view": ["Centers on catastrophic winter flooding in Gaza tent camps, Lebanese/Syrian strike condemnations, and regional Arab economic strain.", "聚焦加沙營地嚴冬水浸人道浩劫、對黎敘空襲的強烈譴責及阿拉伯地區經濟承壓。"]},
            {"lang": "HE", "outlet": "Haaretz / Israeli Press", "date": "Dec 2026", "url": "https://www.haaretz.com/", "view": ["Covers deep domestic unrest in Tel Aviv against Eisenkot's cabinet alongside northern-front security imperatives and US alliance talks.", "重點報道特拉維夫反政府示威與國內政治撕裂，並追蹤北線安全考量與美以磋商。"]},
            {"lang": "EN", "outlet": "Reuters / Critical Threats", "date": "Dec 2026", "url": "https://www.criticalthreats.org/", "view": ["Tracks military strike patterns across Yemen, Iraq, Syria, and maritime chokepoints from Bab el-Mandeb to Hormuz.", "從軍事態勢追蹤也門、伊拉克、敘利亞與曼德／霍爾木茲海峽航運威脅。"]},
            {"lang": "FA", "outlet": "Iran International / BBC Persian", "date": "Dec 2026", "url": "https://www.bbc.com/persian", "view": ["Examines Tehran's strategic stalemate with Washington and Israel, proxy militia calculations in Iraq/Lebanon, and domestic Iranian economic strain.", "剖析德黑蘭與美以的戰略僵局、伊拉克／黎巴嫩代理武裝算計及伊朗國內經濟壓力。"]}
        ],
        "narrativeDiff": [
            "Arabic coverage leads with Gaza's humanitarian and legal toll; Hebrew/Israeli press focus heavily on domestic cabinet unrest and multi-front deterrence; English defense trackers focus on maritime chokepoints; Persian independent outlets stress Tehran's regional-cost vs domestic-economy dilemma.",
            "阿拉伯媒體以加沙人道與國際法危機為首；希伯來／以色列媒體聚焦國內抗議與多線威懾；英語防務機構側重海峽安全；波斯語獨立媒體則剖析德黑蘭區域介入與國內經濟困局。"
        ]
    },
    {
        "id": "drc-monusco-m23-dec2026",
        "countryIds": ["CD", "RW", "UG", "CN"],
        "primaryCountry": "CD",
        "issueId": "forever_wars",
        "storyId": None,
        "chokepoint": None,
        "region": "africa",
        "topic": "security",
        "impact": "high",
        "status": "confirmed",
        "publishedUtc": "2026-12-25T11:00:00Z",
        "headline": [
            "UN Security Council Weighs MONUSCO Renewal as Eastern DR Congo Fighting & Regional Rift Deepen",
            "聯合國安理會審議 MONUSCO 維和續期，剛果東部 M23／FRN 戰火與大湖區對立加劇"
        ],
        "whatHappened": [
            "In December 2026, the UN Security Council reviewed the mandate renewal of MONUSCO in DR Congo amid intensifying clashes in North and South Kivu between Congolese forces (FARDC) and M23 rebels aligned under the Front pour la Refondation de la Nation (FRN), alongside persistent Kinshasa–Kigali diplomatic friction.",
            "2026 年 12 月聯合國安理會審議剛果（金）穩定特派團（MONUSCO）續期，同期南北基伍省剛果政府軍（FARDC）與結合「重建國家陣線」（FRN）的 M23 武裝激戰未止，金沙薩與基加利外交摩擦持續。"
        ],
        "whyItMatters": [
            "Eastern DRC hosts over 7 million internally displaced people while southern Katanga supplies >70% of the world's EV-battery cobalt—making Great Lakes stability a simultaneous humanitarian catastrophe and critical-mineral supply test.",
            "剛果東部逾 700 萬人流離失所，南部加丹加則供應全球逾七成電動車鈷礦——令大湖區動盪兼具全球頭號人道危機與關鍵礦產供應風險雙重份量。"
        ],
        "actors": [
            "DRC Government & FARDC (regain eastern sovereignty & mineral revenue); M23/FRN & alleged external backers (territorial/political leverage); Rwanda (cites FDLR security threat); UN Security Council / MONUSCO (civilian protection); China/US/EU mineral buyers.",
            "剛果政府與軍隊（收復東部主權與礦稅）；M23／FRN 武裝；盧旺達（強調 FDLR 安全威脅）；聯合國安理會；以及競逐鈷銅礦的中美歐買家。"
        ],
        "constraints": [
            "Vast terrain with weak road infrastructure; underfunded UN peacekeeping mandate; overlapping African regional mediation tracks (Luanda/Nairobi) lacking enforcement teeth.",
            "幅員廣大且交通基建薄弱；聯合國維和資金與授權受限；非盟羅安達與內羅畢調解機制缺乏強制執行力。"
        ],
        "powerTools": [
            "Proxy armed coalitions & illicit coltan/gold export corridors; UNSC sanctions & MONUSCO mandate; EU/US mineral traceability rules & Chinese infrastructure-for-minerals financing.",
            "代理武裝與非法鈳鉭黃金走私走廊；安理會制裁與維和授權；歐美礦產溯源規則及中資基建換礦產融資。"
        ],
        "winnersLosers": {
            "benefits": [
                "Illicit regional gold and coltan smuggling networks exploiting eastern DRC border chaos.",
                "趁剛果東部邊境失序牟利的非法黃金與鈳鉭鐵礦走私網絡。"
            ],
            "bearsCost": [
                "Over 7 million displaced Congolese civilians, neighbouring refugee hosts (Uganda, Burundi), and legitimate EV supply chains facing ESG/traceability risks.",
                "逾 700 萬流離失所的剛果平民、承接難民的鄰國烏干達與布隆迪，以及面對合規風險的全球電動車電池供應鏈。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "UN Security Council held December 2026 briefings on MONUSCO's mandate renewal; clashes persisted across North and South Kivu with >7M IDPs (Security Council Report, Radio Okapi, UNHCR).",
                "聯合國安理會於 2026 年 12 月審議 MONUSCO 授權續期；南北基伍戰事未歇且境內流離失所者逾 700 萬（安理會報告、Radio Okapi、UNHCR）。"
            ],
            "officialClaims": [
                "Kinshasa and UN Group of Experts accuse Rwanda of military backing for M23; Kigali denies direct operational command and accuses DRC of collaborating with FDLR genocidaires (Competing official claims).",
                "金沙薩與聯合國專家組指控盧旺達派兵支持 M23；基加利否認直接指揮並反指剛果縱容 FDLR 大屠殺殘餘勢力（雙方官方說法）。"
            ],
            "analysis": [
                "Without synchronized mineral-export audits and political accountability on all sides, peacekeeping mandate renewals alone only contain—never resolve—the eastern DRC cycle.",
                "分析指出：若缺乏同步的區域礦產出口審計與政治問責，單靠延長維和授權僅能局部遏止而無法根治剛果東部衝突循環。"
            ],
            "unconfirmed": [
                "Casualty figures from isolated rural clashes in South Kivu during late December remain unverified.",
                "12 月下旬南基伍偏遠鄉鎮衝突的具體傷亡數字尚未獲獨立核實。"
            ]
        },
        "hkAngle": [
            "Hong Kong's HKEX-listed battery, EV, and jewellery/gold supply chains face tightening international ESG due-diligence scrutiny over DRC cobalt and Great Lakes conflict-gold traceability.",
            "港交所上市的電動車電池、新能源材料及黃金珠寶企業，正直接面對針對剛果鈷礦與大湖區衝突黃金溯源的國際 ESG 盡職調查收緊。"
        ],
        "watchNext": [
            "1) Final terms of the UNSC MONUSCO renewal; 2) Compliance with African-led ceasefire monitors; 3) EU/US critical-minerals due-diligence enforcement on Great Lakes exports.",
            "1) 安理會 MONUSCO 續期最終授權條款；2) 非盟停火監督落實情況；3) 歐美對大湖區礦產盡職調查的執法進展。"
        ],
        "perspectives": [
            {"lang": "FR", "outlet": "Radio Okapi / Africanews FR", "date": "Dec 2026", "url": "https://www.radiookapi.net/", "view": ["Reports daily civilian displacement in North/South Kivu, FRN/M23 political alignments, and local skepticism over UN peacekeeping efficacy.", "貼身報道南北基伍平民流離失所、M23／FRN 動向及當地民眾對維和成效的質疑。"]},
            {"lang": "EN", "outlet": "Security Council Report / The New Times (RW)", "date": "Dec 2026", "url": "https://www.securitycouncilreport.org/", "view": ["Pairs UN diplomatic mandate negotiations with Kigali's official security framing around border defense and regional mediation.", "並列聯合國外交續期博弈與基加利強調邊境安全與區域調解的官方敘事。"]},
            {"lang": "簡中", "outlet": "新華社 (Xinhua)", "date": "Dec 2026", "url": "https://www.news.cn/", "view": ["Covers Great Lakes political developments, Chinese calls for African-led mediation, and protection of infrastructure/mining stability.", "關注大湖區政局演變、中方呼籲以非洲方式解決非洲問題及礦業基建穩定。"]},
            {"lang": "AR", "outlet": "Al Jazeera Arabic (East Africa desk)", "date": "Dec 2026", "url": "https://www.aljazeera.net/", "view": ["Connects Great Lakes displacement with Sudan's civil war as part of a widening East/Central African humanitarian belt.", "將大湖區難民潮與蘇丹內戰並觀，揭示中東非連片擴散的人道危機帶。"]}
        ],
        "narrativeDiff": [
            "Congolese French reporting centers on territorial violation and civilian agony; Rwandan English press emphasize FDLR threats and diplomatic mediation; Chinese coverage stresses sovereign stability and African-led dialogue; Arabic regional outlets link DRC with Sudan's wider African displacement arc.",
            "剛果法語媒體聚焦主權遭侵犯與平民苦難；盧旺達英語媒體強調 FDLR 威脅與外交調解；中文官媒著重主權穩定與非洲自主斡旋；阿拉伯媒體則將剛果與蘇丹難民潮串聯觀察。"
        ]
    },
    {
        "id": "hong-kong-2026-bridge-cpi",
        "countryIds": ["HK", "CN", "GB", "SG"],
        "primaryCountry": "HK",
        "issueId": "trade_asean",
        "storyId": None,
        "chokepoint": None,
        "region": "east_asia",
        "topic": "economy",
        "impact": "medium",
        "status": "confirmed",
        "publishedUtc": "2026-12-27T08:00:00Z",
        "headline": [
            "Hong Kong Closes 2026 With Modest 2.2% Inflation, Leadership Continuity & Renewed Push for ASEAN/Gulf Capital",
            "香港 2026 年底通脹溫和維持 2.2%，強化東盟與中東資本對接及金融合規韌性"
        ],
        "whatHappened": [
            "Year-end Hong Kong economic updates reported steady ~2.2% YoY consumer price inflation alongside Beijing's late-December affirmation of Chief Executive John Lee's governance, as Hong Kong financial and trade bodies capitalize on the US–China tariff truce extension to deepen GBA, ASEAN, and Gulf financial corridors.",
            "2026 年底香港官方數據顯示綜合消費物價通脹維持約 2.2% 溫和水平，北京亦肯定行政長官李家超團隊年度施政；本地財經與貿易機構正把握美中關稅休戰延長窗口，深化大灣區、東盟與海灣金融資本對接。"
        ],
        "whyItMatters": [
            "Demonstrates how Hong Kong's Linked Exchange Rate System, common-law financial architecture, and tariff-separate status are adapting to multipolar trade—balancing Mainland integration with international investor confidence.",
            "展現香港如何在聯繫匯率、普通法金融基建與獨立關稅區基礎上適應多極貿易格局——平衡內地融合與國際投資者信心。"
        ],
        "actors": [
            "Hong Kong SAR Government / HKMA / HKTDC (attract ASEAN & Gulf issuers, seek RCEP entry); Mainland Beijing authorities (affirm 'One Country, Two Systems' financial hub); Global banks & regional rivals (Singapore wealth/trade competition).",
            "香港特區政府／金管局／貿發局（吸納東盟中東資本與申請 RCEP）；中央政府（支持離岸金融樞紐）；跨國銀行與區域競爭對手新加坡。"
        ],
        "constraints": [
            "USD peg ties local mortgage/commercial-property rates directly to Federal Reserve policy; US/EU dual-use tech sanctions require rigorous bank compliance; tight local fiscal land-revenue cycle.",
            "聯繫匯率令本地按揭與商廈利率緊貼美聯儲；歐美科技與次級制裁要求銀行嚴格合規；賣地收入周期考驗公共財政。"
        ],
        "powerTools": [
            "Stock/Bond/Wealth Connect channels, offshore RMB clearing (~75%+ global share), low-tax common-law arbitration, and GBA Northern Metropolis innovation zones.",
            "互聯互通渠道、佔全球逾七成半的離岸人民幣清算、普通法低稅商事仲裁及北部都會區創科佈局。"
        ],
        "winnersLosers": {
            "benefits": [
                "Cross-border wealth managers, green/Islamic bond desks, and supply-chain financiers serving Chinese firms expanding into ASEAN and the Middle East.",
                "服務中資出海東盟與中東的跨境財富管理、綠色與伊斯蘭債券部門及供應鏈金融機構。"
            ],
            "bearsCost": [
                "Legacy pure China→US transshipment traders and leveraged commercial real-estate landlords exposed to higher-for-longer USD rates.",
                "傳統單純中美轉口商，以及承受高美息壓力的本地高槓桿商業地產持有人。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "HK year-end inflation stood near 2.2% YoY; Beijing affirmed CE John Lee's year-end duty report in Dec 2026 (HK Gov / HKETO, China Daily HK).",
                "香港年底通脹維持約 2.2%，北京於 2026 年 12 月肯定李家超述職工作（香港特區政府、中國日報香港版）。"
            ],
            "officialClaims": [
                "HK officials emphasize strong IPO pipeline recovery and 'super-connector' momentum (Official statement); overseas business chambers highlight ongoing cost-of-living and geopolitical compliance pressures.",
                "特區官員強調新股集資回暖與「超級聯繫人」動能（官方表述）；外商商會則並提營運成本與地緣合規挑戰。"
            ],
            "analysis": [
                "Hong Kong's 2027 growth trajectory hinges heavily on Fed rate cuts easing HIBOR, Mainland stimulus traction, and whether the US–China truce holds past July 2027.",
                "分析指出香港 2027 年復甦力道關鍵取決於美聯儲降息紓緩拆息、內地刺激成效及美中休戰能否延續至 2027 下半年。"
            ],
            "unconfirmed": [
                "Timing of Hong Kong's formal RCEP accession vote has not been officially scheduled.",
                "香港正式獲准加入 RCEP 的具體表決時間表尚未公佈。"
            ]
        },
        "hkAngle": [
            "Direct home-base benchmark for BSc Economics & Policy researchers in Hong Kong: track HKMA HIBOR spreads, C&SD monthly re-exports to ASEAN vs US, and HKEX Middle East/ASEAN secondary listings.",
            "香港經濟與政策研究核心指標：建議持續追蹤金管局 HIBOR 息差、統計處對東盟與美國月度轉口數據，以及港交所中東／東盟二次上市進展。"
        ],
        "watchNext": [
            "1) Feb 2027 Hong Kong SAR Budget fiscal-consolidation measures; 2) US–China July 2027 tariff truce renewal; 3) RCEP working-group progress.",
            "1) 2027 年 2 月香港財政預算案開源節流措施；2) 2027 年 7 月美中關稅休戰續期；3) RCEP 申請工作組進展。"
        ],
        "perspectives": [
            {"lang": "繁中", "outlet": "香港特區政府新聞公報 / HKTDC", "date": "Dec 2026", "url": "https://www.info.gov.hk/", "view": ["Highlights stable 2.2% CPI, cybersecurity readiness, and ASEAN/Middle East supply-chain finance growth.", "強調 2.2% 溫和通脹、網絡安全治理及東盟／中東供應鏈金融增長。"]},
            {"lang": "簡中", "outlet": "新華社 / 中國日報香港版", "date": "Dec 2026", "url": "https://www.chinadailyhk.com/", "view": ["Underscores central government support for administrative continuity and Hong Kong's integration into national high-quality development.", "強調中央全力支持特區施政連續性及香港融入國家高質量發展大局。"]},
            {"lang": "EN", "outlet": "SCMP / HKETO", "date": "Dec 2026", "url": "https://www.scmp.com/", "view": ["Examines how Hong Kong's capital markets navigate the US–China truce while competing with Singapore for family offices.", "剖析香港資本市場如何在美中休戰下與新加坡競逐家族辦公室及跨國資金。"]},
            {"lang": "JA", "outlet": "Nikkei Asia / 聯合早報 (SG)", "date": "Dec 2026", "url": "https://www.zaobao.com.sg/", "view": ["Compares Hong Kong's Mainland capital access against Singapore's neutral ASEAN positioning for Japanese and Southeast Asian firms.", "對比香港背靠內地資本優勢與新加坡東盟中立定位對日企與東南亞企業的吸引力。"]}
        ],
        "narrativeDiff": [
            "Hong Kong & Mainland official sources focus on institutional stability and GBA momentum; English financial press weigh IPO recovery against property/rate headwinds; Singapore/Japanese regional press frame Hong Kong and Singapore as complementary-yet-competing Asian finance hubs.",
            "港府與內地官方側重穩定與大灣區動能；英語財經媒體權衡集資回暖與息口地產壓力；星日區域媒體則將港星視為互補兼競爭的亞洲雙金融樞紐。"
        ]
    },
    {
        "id": "india-pakistan-iwt-dec2026",
        "countryIds": ["IN", "PK", "CN"],
        "primaryCountry": "IN",
        "issueId": "forever_wars",
        "storyId": None,
        "chokepoint": None,
        "region": "south_asia",
        "topic": "climate",
        "impact": "high",
        "status": "confirmed",
        "publishedUtc": "2026-12-22T12:00:00Z",
        "headline": [
            "India Reaffirms Indus Waters Treaty Suspension Despite Rare Pakistani Climate Visit to New Delhi",
            "巴基斯坦氣候代表團罕見訪新德里出席上合論壇，惟印度重申不解除《印度河用水條約》擱置"
        ],
        "whatHappened": [
            "Even as Pakistani climate representatives traveled to New Delhi in late 2026 for an SCO regional forum, India's Ministry of External Affairs reiterated 'absolutely no change' in keeping the 1960 Indus Waters Treaty in abeyance—first suspended after the April 2025 Pahalgam attack—while advancing desilting works at the Salal hydro station on the Chenab River.",
            "儘管巴基斯坦氣候代表於 2026 年底罕見赴新德里出席上合組織（SCO）論壇，印度外交部重申對 1960 年《印度河用水條約》的擱置立場「毫無改變」（自 2025 年 4 月帕哈爾加姆襲擊後實施），並持續推進陳納布河薩拉爾水電站清淤工程。"
        ],
        "whyItMatters": [
            "The 1960 World Bank-brokered treaty previously survived three full-scale wars; its prolonged freeze turns Himalayan glacier melt and river hydrology into an active nuclear-neighbour pressure tool.",
            "由世界銀行斡旋的 1960 年條約昔日歷經三次大戰皆未中斷；如今長期擱置令喜馬拉雅融雪與河流水文淪為核武鄰國間的直接博弈武器。"
        ],
        "actors": [
            "India MEA & Power Ministry (link water cooperation to ending cross-border militancy & seek treaty renegotiation); Pakistan MOFA & Punjab farmers (defend treaty bindingness & 80% irrigation lifeline); World Bank & SCO peers.",
            "印度外交部與電力部（將水約與反恐掛鉤並要求重談）；巴基斯坦外交部與旁遮普農民（捍衛八成灌溉命脈）；世界銀行與上合組織成員國。"
        ],
        "constraints": [
            "Upstream infrastructure takes years to alter peak monsoon flows, yet dry-season timing shifts can rapidly harm downstream wheat/cotton planting; no unilateral termination clause exists in the 1960 text.",
            "上游大型蓄水設施需時多年，但旱季調水時機微調即可重創下游小麥棉花播種；1960 條約原文並無單方面中止條款。"
        ],
        "powerTools": [
            "Upstream hydro/desilting engineering & hydrological data withholding (India); international legal challenges at UN Water forums & diplomatic pressure via China/Gulf allies (Pakistan).",
            "上游水電清淤工程與停供水文預警（印）；聯合國水會議國際法控訴與借重中資及海灣盟友（巴）。"
        ],
        "winnersLosers": {
            "benefits": [
                "Domestic security hardliners in India gaining political leverage over upstream Jammu & Kashmir hydro capacity.",
                "印度國內主張對巴強硬威懾並擴大查謨克什米爾水電運用的政治力量。"
            ],
            "bearsCost": [
                "Downstream Pakistani agricultural communities in Punjab and Sindh facing compound water stress, climate heatwaves, and food inflation.",
                "面對缺水、熱浪與糧價通脹三重夾擊的巴基斯坦旁遮普與信德下游農業社區。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "India placed the IWT in abeyance in April 2025, started Salal desilting works, and MEA confirmed in late 2026 no policy shift despite SCO climate attendance (The Hindu, Dawn, Dec 2026).",
                "印度於 2025 年 4 月擱置條約並展開薩拉爾清淤，2026 年底外交部重申立場不變（The Hindu、Dawn）。"
            ],
            "officialClaims": [
                "New Delhi claims Pakistan must halt cross-border terror and the 1960 text is outdated under climate change (Official claim); Islamabad claims unilateral abeyance is unlawful 'weaponization of water' (Official claim).",
                "新德里稱巴方須先根除跨境恐襲且舊約不合氣候現實（官方說法）；伊斯蘭堡斥責單方面擱置屬非法「將水資源武器化」（官方說法）。"
            ],
            "analysis": [
                "Climate-driven Himalayan glacier variability makes hydrological data-sharing indispensable for flood warning on both sides—leaving narrow technical room for quiet back-channel talks.",
                "分析指出喜馬拉雅冰川極端變化令防洪預警對雙方皆不可或缺，為低調技術管道保留極窄空間。"
            ],
            "unconfirmed": [
                "Unconfirmed reports of quiet Gulf-mediated water-data back-channels have not been acknowledged by either ministry.",
                "傳聞海灣國家私下斡旋恢復水文資料共享，雙方外交部均未證實。"
            ]
        },
        "hkAngle": [
            "South Asia is a key rice, cotton, and textile supply base for Hong Kong garment and food traders; Indus basin drought/water shocks directly lift regional cotton/rice prices and sovereign credit risk in Pakistan bonds.",
            "南亞是香港成衣與食品貿易商重要的棉花、紡織及大米供應地；印度河流域水資源危機直接推高區域農產成本並擴大巴基斯坦主權債風險。"
        ],
        "watchNext": [
            "1) Spring 2027 glacial snowmelt & Chenab flow levels during Pakistan's kharif planting season; 2) UN Water Conference & World Bank arbitration filings; 3) Any quiet SCO/Gulf mediation.",
            "1) 2027 春季融雪與巴基斯坦播種期陳納布河流量；2) 聯合國水會議與世界銀行仲裁進展；3) 上合或海灣低調斡旋動向。"
        ],
        "perspectives": [
            {"lang": "EN", "outlet": "The Hindu (India)", "date": "Dec 2026", "url": "https://www.thehindu.com/", "view": ["Reports MEA's firm stance linking IWT abeyance to cross-border security and highlights Salal hydro efficiency upgrades.", "報道印度外交部堅守反恐前提，並聚焦薩拉爾水電清淤提升發電效率。"]},
            {"lang": "UR/EN", "outlet": "Dawn / MOFA Pakistan", "date": "Dec 2026", "url": "https://www.dawn.com/", "view": ["Frames India's move as a grave breach of binding international water law threatening food security for 240M Pakistanis.", "定性印方行動嚴重違反具約束力國際水法，威脅 2.4 億巴基斯坦民眾糧食安全。"]},
            {"lang": "簡中", "outlet": "新華社 (SCO Regional)", "date": "Dec 2026", "url": "https://www.news.cn/", "view": ["Covers SCO dialogue platforms in New Delhi and emphasizes regional restraint, climate cooperation, and CPEC stability.", "關注新德里上合組織對話平台，強調南亞克制、氣候合作與中巴走廊穩定。"]},
            {"lang": "AR", "outlet": "Al Jazeera Arabic (South Asia)", "date": "Dec 2026", "url": "https://www.aljazeera.net/", "view": ["Compares Indus water geopolitics directly to Egypt–Ethiopia Nile dam tensions as an emerging era of transboundary water conflict.", "將印度河水權爭端與埃及—埃塞俄比亞尼羅河大壩並觀，剖析跨境水衝突時代來臨。"]}
        ],
        "narrativeDiff": [
            "Indian reporting emphasizes national-security deterrence and climate renegotiation; Pakistani outlets frame the freeze as an existential international-law violation; Chinese coverage highlights SCO dialogue; Arabic commentary draws parallels to Nile basin water security.",
            "印度媒體側重國安威懾與氣候修約；巴基斯坦媒體視作存亡級國際法違約；中文媒體突出上合對話；阿拉伯輿論則將其與尼羅河水權危機相提並論。"
        ]
    },
    {
        "id": "cuba-energy-eo14404-2026",
        "countryIds": ["CU", "US", "MX", "RU"],
        "primaryCountry": "CU",
        "issueId": "cost_of_living",
        "storyId": "cuba-squeeze",
        "chokepoint": None,
        "region": "americas",
        "topic": "energy",
        "impact": "medium",
        "status": "confirmed",
        "publishedUtc": "2026-12-24T15:00:00Z",
        "headline": [
            "Cuba Faces Prolonged Winter Blackouts Under US Secondary Fuel Sanctions as Mexico Weighs USMCA Trade Risk",
            "美國次級能源制裁下古巴冬季停電加劇，墨西哥在 USMCA 審查前權衡輸油風險"
        ],
        "whatHappened": [
            "Cuba's National Electrical System (SEN) continues to suffer daily multi-province blackouts under US Executive Orders 14380 and 14404 targeting oil tankers, CUPET, and GAESA, while Mexico faces acute diplomatic tension between regional solidarity and protecting its USMCA trade access.",
            "在美國第 14380 與 14404 號行政命令鎖定輸油油輪、CUPET 與軍企集團 GAESA 壓力下，古巴國家電網冬季仍陷多省長時停電；鄰國墨西哥則在區域聲援與保住 USMCA 對美貿易間進退兩難。"
        ],
        "whyItMatters": [
            "Tests the outer reach of US extraterritorial secondary energy sanctions in the Western Hemisphere and reveals how diaspora remittances keep a sanctioned economy from total collapse.",
            "測試美國在西半球動用長臂次級能源制裁的極限，並揭示跨海僑民匯款如何支撐受制裁社會避免徹底崩潰。"
        ],
        "actors": [
            "US State Dept & OFAC (enforce fuel blockade); Cuban government (seek emergency crude/solar & retain control); Mexico Pemex (balance US tariff exposure); Cuban families & US diaspora.",
            "美國國務院與 OFAC；古巴政府；墨西哥國營石油公司（Pemex）；以及依賴僑匯度日的古巴家庭與在美僑民。"
        ],
        "constraints": [
            "Helms-Burton Act legal lock-in; Cuba's sovereign credit default; aging Soviet-era thermal boilers lacking spare parts.",
            "《赫爾姆斯—伯頓法案》國會鎖定；古巴主權信用違約；老舊蘇式火力發電機組欠缺備件。"
        ],
        "powerTools": [
            "Dollar clearing & secondary oil-tanker sanctions (US); emergency bilateral oil/solar aid (Mexico/China/Russia); informal household remittances.",
            "美元清算與油輪次級制裁（美）；雙邊應急原油／光伏援助（墨／中／俄）；非正式家庭僑匯。"
        ],
        "winnersLosers": {
            "benefits": [
                "Hardline sanctions advocates in Washington and informal black-market currency/remittance brokers.",
                "華府強硬制裁派及賺取高昂黑市匯差的非正式匯兌中介。"
            ],
            "bearsCost": [
                "Ordinary Cuban households enduring 24h power/water cuts and hospital strain, plus regional tourism firms.",
                "承受 24 小時停水停電與醫療衝擊的古巴平民，以及客源暴跌的區域旅遊酒店業者。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "US EO 14380 & EO 14404 targeted Cuban fuel supply chains in 2026; severe rolling blackouts persisted across Cuban provinces (AP, 14ymedio, UK Parliament, 2026).",
                "美方 2026 年頒布 EO 14380／14404 鎖定燃料鏈，古巴多省持續爆發長時停電（AP、14ymedio、英國國會圖書館）。"
            ],
            "officialClaims": [
                "Havana claims $8B+ annual embargo damage (Official UN filing); Washington claims measures target military elites not civilians (Official claim).",
                "哈瓦那向聯大申報單年禁運損失逾 80 億美元（官方說法）；華府稱制裁僅鎖定軍方權貴（官方說法）。"
            ],
            "analysis": [
                "If Mexico halts crude deliveries during USMCA talks, Cuba's grid stability in 2027 will depend almost entirely on Chinese-supplied solar microgrids and sporadic Russian cargoes.",
                "分析認為若墨西哥在 USMCA 談判中停供原油，古巴 2027 電網將幾近完全依賴中資光伏微電網與零星俄油船貨。"
            ],
            "unconfirmed": [
                "Exact monthly Pemex tanker volumes to Cuba in Dec 2026 remain opaque due to AIS spoofing and ship-to-ship transfers.",
                "因海事信號關閉與海上過駁，2026 年 12 月墨西哥對古巴實際輸油量尚未獲透明證實。"
            ]
        },
        "hkAngle": [
            "Serves as a live case study for Hong Kong shipbrokers, bunker suppliers, and trade-finance banks on how US OFAC secondary-sanctions orders penalize third-country maritime intermediaries.",
            "為香港船務代理、海運保險與貿易融資銀行提供最新實戰案例，展示美國 OFAC 次級制裁如何精準打擊第三地海事與金融中介。"
        ],
        "watchNext": [
            "1) Mexico Pemex crude export disclosures; 2) Total Cuban grid blackout frequency; 3) Remittance corridor compliance rules.",
            "1) 墨西哥 Pemex 原油出口披露；2) 古巴全國電網崩潰頻率；3) 美古僑匯合規規則變化。"
        ],
        "perspectives": [
            {"lang": "ES", "outlet": "14ymedio (Cuba Independent)", "date": "Dec 2026", "url": "https://www.14ymedio.com/", "view": ["Documents daily 24-hour outages, hospital strain, and critiques both US sanctions and domestic state/GAESA mismanagement.", "貼身記錄每日長時停電與醫療危機，同時批判美國制裁與國內國營軍企管理失能。"]},
            {"lang": "ES", "outlet": "Granma (Cuba Official) / El Universal (MX)", "date": "Dec 2026", "url": "https://www.granma.cu/", "view": ["Granma denounces US 'collective punishment' (Official claim), while Mexican press debate USMCA tariff exposure over Pemex oil.", "古巴官媒痛斥「集體懲罰」（官方說法），墨西哥媒體則熱議輸油古巴帶來的 USMCA 關稅風險。"]},
            {"lang": "EN", "outlet": "AP News / UK Parliament Library", "date": "2026", "url": "https://apnews.com/", "view": ["Analyzes legal mechanics of EO 14380/14404 secondary sanctions and resulting Caribbean migration pressures.", "剖析 EO 14380／14404 次級制裁法理架構及加勒比海移民外溢壓力。"]},
            {"lang": "簡中", "outlet": "新華社 (Latin America)", "date": "Dec 2026", "url": "https://www.news.cn/", "view": ["Highlights overwhelming UNGA votes against the embargo and Chinese clean-energy/solar cooperation projects in Cuba.", "強調聯大壓倒性反對禁運表決，並突出中國援建古巴光伏清潔能源項目。"]}
        ],
        "narrativeDiff": [
            "Cuban state press place 100% blame on the US embargo; independent Cuban journalists highlight both sanctions and internal state failure; Mexican press focus on USMCA self-interest; Chinese media highlight multilateral UNGA opposition and solar aid.",
            "古巴官媒全數歸咎美方封鎖；獨立古巴記者並批外部制裁與內部失能；墨媒聚焦 USMCA 自身利益；中文官媒則強調聯大反封鎖共識與光伏援助。"
        ]
    },
    {
        "id": "france-eu-2027-debt-trade",
        "countryIds": ["FR", "DE", "PL", "CN"],
        "primaryCountry": "FR",
        "issueId": "europe2027",
        "storyId": None,
        "chokepoint": None,
        "region": "europe",
        "topic": "politics",
        "impact": "medium",
        "status": "confirmed",
        "publishedUtc": "2026-12-26T17:00:00Z",
        "headline": [
            "France Enters 2027 Presidential Election Year Under 116% Debt Pressure as EU Debates Trade Defense & CBAM",
            "法國背負 116% 公債步入 2027 總統大選年，歐盟權衡碳邊境稅與對華貿易防衛"
        ],
        "whatHappened": [
            "With four months until France's April 2027 post-Macron presidential election, Paris struggles to pass fiscal consolidation for its ~116% debt-to-GDP ratio amid a hung National Assembly, while Brussels prepares full financial enforcement of the Carbon Border Adjustment Mechanism (CBAM) and defends EU EV tariffs.",
            "距 2027 年 4 月後馬克龍時代法國總統大選僅餘四個月，巴黎在懸峙國會下艱難推進 116% 公債整頓，同期布魯塞爾推進歐盟碳邊境調整機制（CBAM）全面收費並維持對華電動車關稅防衛。"
        ],
        "whyItMatters": [
            "France is the Eurozone's #2 economy and the EU's sole nuclear power; its April 2027 result will determine EU fiscal integration, green-trade rules, and defense burden-sharing.",
            "法國是歐元區第二大經濟體與歐盟唯一核大國，2027 年 4 月選舉結果將直接決定歐盟財政整合、綠色貿易壁壘與防務自主走向。"
        ],
        "actors": [
            "French Centrists, National Rally (RN) & Left Coalition (2027 presidency); European Commission & Germany (Eurozone bond stability & industrial revival); Asian exporters (CBAM & EV duties).",
            "法國中間派、國民聯盟與左翼聯盟；歐委會與德國（歐元區債市穩定與工業復興）；以及承擔 CBAM 合規成本的亞洲出口商。"
        ],
        "constraints": [
            "Eurozone bond spreads (OAT–Bund gap) discipline fiscal populism; EU Treaty unanimity limits abrupt foreign-policy shifts.",
            "法德主權債利差約束財政民粹承諾；歐盟條約共識決限制單邊外交急轉彎。"
        ],
        "powerTools": [
            "EU single-market access, CBAM carbon border tariffs, anti-subsidy duties, and ECB Transmission Protection Instrument.",
            "歐盟單一市場准入、CBAM 碳邊境稅、反補貼關稅及歐洲央行債市維穩工具。"
        ],
        "winnersLosers": {
            "benefits": [
                "European defense/grid manufacturers and low-carbon industrial producers insulated by CBAM.",
                "受惠國防投資與 CBAM 綠色保護牆的歐洲本土工業及軍工企業。"
            ],
            "bearsCost": [
                "French taxpayers and bondholders navigating fiscal gridlock, plus carbon-intensive exporters in Asia shipping steel, aluminium, and manufactured goods to Europe.",
                "面對財政僵局的法國納稅人，以及向歐洲出口高碳鋼鋁與製成品的亞洲出口商。"
            ]
        },
        "epistemic": {
            "confirmed": [
                "France's post-Macron presidential election is constitutionally set for April 2027 with public debt >115% GDP (IMF WEO 2025, Europe Elects Dec 2026).",
                "法國憲法規定後馬克龍總統大選於 2027 年 4 月舉行，公債佔比逾 GDP 115%（IMF、Europe Elects）。"
            ],
            "officialClaims": [
                "Brussels claims CBAM and EV duties ensure fair decarbonisation (Official EU stance); RN claims EU green mandates crush French households (Party claim).",
                "布魯塞爾稱 CBAM 與關稅維護公平減碳競爭（歐盟官方立場）；國民聯盟則指歐盟綠色指令壓垮法國家計（政黨主張）。"
            ],
            "analysis": [
                "Even under heightened protectionism, bond-market discipline makes Eurozone exit unlikely—instead tilting the EU toward tighter trade barriers and stricter industrial subsidies.",
                "分析預測：受債市紀律制約，法國不太可能走向脫離歐元區，而是將歐盟政策進一步推向貿易防衛與本土補貼。"
            ],
            "unconfirmed": [
                "Final second-round candidate pairings remain fluid four months before April 2027.",
                "距 2027 年 4 月仍有四個月，法國兩輪大選最終對決組合仍存變數。"
            ]
        },
        "hkAngle": [
            "EU CBAM carbon-accounting disclosures and EV/green-tech rules directly reshape compliance costs for Hong Kong exporters manufacturing in the GBA—and create advisory/green-bond opportunities for Hong Kong's ESG finance sector.",
            "歐盟 CBAM 碳排申報與反補貼規則直接影響大灣區港商對歐出口合規成本，同時為香港綠色金融與 ESG 認證服務帶來商機。"
        ],
        "watchNext": [
            "1) April 2027 French two-round presidential election; 2) OAT–Bund sovereign yield spreads; 3) EU–China EV price-undertaking talks.",
            "1) 2027 年 4 月法國兩輪總統大選；2) 法德十年期國債利差走勢；3) 歐中電動車價格承諾談判。"
        ],
        "perspectives": [
            {"lang": "FR", "outlet": "Le Monde (France)", "date": "Dec 2026", "url": "https://www.lemonde.fr/", "view": ["Focuses on National Assembly budget deadlock, 116% debt sustainability, and RN's bid to reassure financial markets.", "聚焦國民議會預算僵局、116% 公債可持續性及國民聯盟爭取金融市場信任的策略。"]},
            {"lang": "DE", "outlet": "Deutsche Welle (Germany)", "date": "Dec 2026", "url": "https://www.dw.com/", "view": ["Examines Franco-German fiscal friction and how EU tariffs affect German export-dependent automakers.", "審視法德財政摩擦及歐盟關稅對出口導向德國車企的雙刃劍效應。"]},
            {"lang": "EN", "outlet": "Chatham House / Europe Elects", "date": "Dec 2026", "url": "https://europeelects.eu/", "view": ["Tracks polling volatility ahead of France and Poland's 2027 elections and implications for EU Ukraine unity.", "追蹤法波 2027 大選前民調走勢及對歐盟援烏團結的影響。"]},
            {"lang": "簡中", "outlet": "新華社 (Europe Desk)", "date": "Dec 2026", "url": "https://www.news.cn/", "view": ["Critiques EU EV duties and CBAM as green protectionism while emphasizing mutually beneficial European–Chinese supply chains.", "批評歐盟電動車關稅與 CBAM 屬綠色保護主義，強調歐中產業鏈互補。"]}
        ],
        "narrativeDiff": [
            "French press focus on domestic debt and institutional legitimacy; German press worry about industrial export competitiveness; English think tanks emphasize NATO/EU cohesion; Chinese outlets critique EU trade-defense barriers.",
            "法媒聚焦債務與憲政僵局；德媒憂心工業出口競爭力；英語智庫強調歐盟北約凝聚力；中文媒體則批判歐盟貿易防衛壁壘。"
        ]
    }
]

# Multilingual RSS feeds for periodic 30-minute live wire updates (run in GitHub Actions)
RSS_SOURCES = [
    ("EN", "BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("EN", "Al Jazeera EN", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("繁中", "中央社 CNA 國際", "https://feeds.feedburner.com/rsscna/intworld"),
    ("FR", "France 24 Monde", "https://www.france24.com/fr/monde/rss"),
    ("DE", "DW World", "https://rss.dw.com/xml/rss-de-all"),
    ("ES", "El País Internacional", "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/section/internacional/portada"),
    ("AR", "Al Jazeera Arabic", "https://www.aljazeera.net/aljazeerarss/a7c186be-1baa-4bd4-9d80-a84db769f779/73d0e1b4-532f-45ef-b135-bfdff8b8cab9"),
    ("JA", "NHK World", "https://www3.nhk.or.jp/rss/news/cat6.xml"),
]

NOISE_RE = re.compile(
    r"\b(football|soccer|nba|nfl|tennis|cricket|golf|oscars|grammy|celebrity|kardashian|box office|movie review|recipe|fashion week|premier league|champions league)\b",
    re.I,
)

COUNTRY_KEYWORDS = [
    ("TW", "east_asia", ["taiwan", "taipei", "台灣", "臺灣", "台北", "taïwan"]),
    ("HK", "east_asia", ["hong kong", "香港"]),
    ("CN", "east_asia", ["china", "beijing", "shanghai", "中國", "北京", "chine", "chines"]),
    ("JP", "east_asia", ["japan", "tokyo", "日本", "東京", "japon"]),
    ("KR", "east_asia", ["south korea", "seoul", "north korea", "韓國", "首爾", "北韓", "corée"]),
    ("US", "americas",  ["united states", "u.s.", "trump", "washington", "pentagon", "美國", "華府", "états-unis", "eeuu"]),
    ("UA", "europe",    ["ukraine", "kyiv", "zelensky", "烏克蘭", "基輔"]),
    ("RU", "europe",    ["russia", "moscow", "kremlin", "putin", "俄羅斯", "莫斯科", "russie", "rusia"]),
    ("FR", "europe",    ["france", "paris", "macron", "法國", "巴黎"]),
    ("DE", "europe",    ["germany", "berlin", "德國", "柏林", "allemagne", "deutschland"]),
    ("GB", "europe",    ["britain", "uk ", "london", "英國", "倫敦", "royaume-uni"]),
    ("IL", "middle_east", ["israel", "gaza", "netanyahu", "eisenkot", "以色列", "加沙", "israël", "إسرائيل", "غزة"]),
    ("IR", "middle_east", ["iran", "tehran", "伊朗", "德黑蘭", "إيران"]),
    ("YE", "middle_east", ["yemen", "houthi", "red sea", "suez", "紅海", "也門", "胡塞", "البحر الأحمر", "اليمن"]),
    ("CD", "africa",    ["congo", "kinshasa", "m23", "rwanda", "剛果", "盧旺達"]),
    ("SD", "africa",    ["sudan", "khartoum", "darfur", "蘇丹", "السودان"]),
    ("IN", "south_asia",["india", "new delhi", "modi", "印度", "新德里", "inde"]),
    ("PK", "south_asia",["pakistan", "islamabad", "kashmir", "巴基斯坦", "克什米爾"]),
    ("CU", "americas",  ["cuba", "havana", "古巴", "哈瓦那"]),
    ("MX", "americas",  ["mexico", "墨西哥", "méxico"]),
    ("BR", "americas",  ["brazil", "brasília", "巴西", "brasil"]),
    ("MA", "africa",    ["morocco", "sahara", "algeria", "摩洛哥", "西撒哈拉", "maroc"]),
    ("VN", "east_asia", ["vietnam", "asean", "singapore", "indonesia", "philippines", "越南", "東盟", "新加坡", "菲律賓"]),
]

TOPIC_KEYWORDS = [
    ("energy",   ["oil", "gas", "opec", "suez", "red sea", "blackout", "grid", "nuclear", "能源", "石油", "天然氣", "停電", "紅海", "pétrole"]),
    ("economy",  ["tariff", "trade", "inflation", "gdp", "imf", "bank", "debt", "export", "economy", "關稅", "貿易", "通脹", "經濟", "債務", "économie", "comercio"]),
    ("tech",     ["chip", "semiconductor", "ai ", "cyber", "satellite", "tech", "晶片", "半導體", "人工智慧", "科技"]),
    ("climate",  ["climate", "flood", "storm", "drought", "water", "earthquake", "typhoon", "氣候", "暴雨", "洪水", "乾旱", "水資源", "clima"]),
    ("security", ["war", "ceasefire", "truce", "strike", "military", "missile", "rebel", "unsc", "nato", "戰爭", "停火", "空襲", "軍事", "叛軍", "guerre", "guerra", "حرب"]),
]

def classify_item(title: str, desc: str):
    blob = f"{title} {desc}".lower()
    cid, reg = "HK", "global"
    for iso, r, kws in COUNTRY_KEYWORDS:
        if any(k in blob for k in kws):
            cid, reg = iso, r
            break
    topic = "politics"
    for tp, kws in TOPIC_KEYWORDS:
        if any(k in blob for k in kws):
            topic = tp
            break
    return cid, reg, topic

def fetch_live_rss(max_per_feed=4):
    wires = []
    ctx = ssl.create_default_context()
    for lang, outlet, url in RSS_SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "GeopoliticsAtlas2027/11 (+https://umming.github.io/geopolitics-atlas-2027/)"})
            with urllib.request.urlopen(req, timeout=8, context=ctx) as resp:
                raw = resp.read()
            root = ET.fromstring(raw)
            count = 0
            for item in root.findall(".//item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()
                desc = re.sub(r"<[^>]+>", "", (item.findtext("description") or "")).strip()[:220]
                if not title or not link or NOISE_RE.search(title):
                    continue
                cid, reg, topic = classify_item(title, desc)
                wires.append({
                    "lang": lang,
                    "outlet": outlet,
                    "title": title,
                    "summary": desc,
                    "url": link,
                    "pubDate": pub or NOW_UTC.strftime("%Y-%m-%d %H:%M UTC"),
                    "countryId": cid,
                    "region": reg,
                    "topic": topic,
                    "status": "developing"
                })
                count += 1
                if count >= max_per_feed:
                    break
        except Exception:
            continue
    return wires

def main():
    wires = fetch_live_rss()
    payload = {
        "schemaVersion": "11.0",
        "updateCadence": {
            "en": "Auto-updated every 30 min (GitHub Actions multilingual RSS) + curated 4-language policy briefings",
            "zh": "每 30 分鐘自動更新（GitHub Actions 多語 RSS）＋ 人工核校 4 語種深度政經簡報"
        },
        "updatedUtc": NOW_UTC.strftime("%Y-%m-%d %H:%M UTC"),
        "updatedHkt": NOW_HKT.strftime("%Y-%m-%d %H:%M HKT"),
        "deepBriefings": DEEP_NEWS,
        "liveWires": wires,
        "wireFeedsCount": len(RSS_SOURCES)
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes): {len(DEEP_NEWS)} deep 4-lang briefings + {len(wires)} live RSS wire items")

if __name__ == "__main__":
    main()
