"""A small multilingual memory store and queries with known answers.

Memories are written the way an assistant stores user facts; queries are
phrased differently from the memory they target (different inflection or
word order), so exact string match is not enough. Hand-written for this
benchmark: 10 memories and 8 queries per language.
"""

MEMORIES = {
    "en": [
        "User is attending a machine learning conference in Boston next March",
        "User's sister Priya works as a nurse at a children's hospital",
        "User prefers vegetarian meals and avoids mushrooms",
        "User is training for a half marathon and runs four mornings a week",
        "User's landlord agreed to replace the broken dishwasher",
        "User is learning to play the cello and practises on Sundays",
        "User adopted a grey rescue cat named Pepper",
        "User's manager asked for the quarterly budget report by Friday",
        "User booked flights to Lisbon for the summer holidays",
        "User is renovating the kitchen and chose blue tiles",
    ],
    "es": [
        "El usuario estudia ingeniería mecánica en la universidad de Sevilla",
        "La hermana del usuario trabaja como abogada en Madrid",
        "El usuario prefiere desayunar tostadas con aceite y tomate",
        "El usuario entrena para una carrera de montaña en los Pirineos",
        "El usuario compró una bicicleta eléctrica para ir al trabajo",
        "Los abuelos del usuario viven en un pueblo cerca de Valencia",
        "El usuario está aprendiendo a tocar la guitarra flamenca",
        "El usuario tiene una reunión con el dentista el jueves",
        "El usuario viajará a Argentina en diciembre para visitar a sus primos",
        "El usuario cultiva tomates y pimientos en el jardín",
    ],
    "hi": [
        "उपयोगकर्ता दिल्ली विश्वविद्यालय में भौतिकी पढ़ता है",
        "उपयोगकर्ता की बहन मुंबई में डॉक्टर है",
        "उपयोगकर्ता शाकाहारी है और उसे पनीर बहुत पसंद है",
        "उपयोगकर्ता हर सुबह पार्क में दौड़ता है",
        "उपयोगकर्ता ने नई किताबें खरीदीं और उपन्यास पढ़ रहा है",
        "उपयोगकर्ता के दादाजी जयपुर के पास एक गाँव में रहते हैं",
        "उपयोगकर्ता सितार बजाना सीख रहा है",
        "उपयोगकर्ता को शुक्रवार तक रिपोर्ट जमा करनी है",
        "उपयोगकर्ता दिवाली पर अपने परिवार से मिलने लखनऊ जाएगा",
        "उपयोगकर्ता की बिल्ली का नाम मोती है",
    ],
    "zh": [
        "用户在上海交通大学学习计算机科学",
        "用户的姐姐在北京当医生",
        "用户喜欢吃四川火锅，但是不吃香菜",
        "用户每天早上在公园跑步",
        "用户计划明年春天去日本旅游",
        "用户的爷爷奶奶住在杭州附近的农村",
        "用户正在学习弹钢琴",
        "用户需要在星期五之前提交季度报告",
        "用户养了一只叫团子的橘猫",
        "用户最近买了一辆电动汽车",
    ],
    "ja": [
        "ユーザーは京都大学で数学を勉強しています",
        "ユーザーの姉は大阪で看護師として働いています",
        "ユーザーは寿司が好きですが、わさびは苦手です",
        "ユーザーは毎朝公園でジョギングをしています",
        "ユーザーは来年の夏に北海道へ旅行する予定です",
        "ユーザーの祖父母は福岡の近くの田舎に住んでいます",
        "ユーザーはギターを習っています",
        "ユーザーは金曜日までに報告書を提出する必要があります",
        "ユーザーは柴犬を飼っていて、名前はコタロウです",
        "ユーザーは最近新しい自転車を買いました",
    ],
}

# (query, index of the memory it should retrieve within its language)
QUERIES = {
    "en": [
        ("which conferences will they attend?", 0),
        ("what does their sister do for work?", 1),
        ("any foods the user avoids?", 2),
        ("how often do they run?", 3),
        ("what happened with the dishwasher?", 4),
        ("which instrument are they practising?", 5),
        ("do they have any cats?", 6),
        ("when is the budget report due?", 7),
    ],
    "es": [
        ("¿qué estudian en la universidad?", 0),
        ("¿dónde trabajan sus hermanas?", 1),
        ("¿qué desayuna normalmente?", 2),
        ("¿para qué carreras está entrenando?", 3),
        ("¿compraron una bicicleta?", 4),
        ("¿en qué pueblos viven los abuelos?", 5),
        ("¿qué guitarras toca?", 6),
        ("¿cuándo son las reuniones con el dentista?", 7),
    ],
    "hi": [
        ("वे किस विश्वविद्यालय में पढ़ते हैं?", 0),
        ("उनकी बहनें कहाँ हैं, क्या कोई डॉक्टर है?", 1),
        ("क्या वे शाकाहारी हैं?", 2),
        ("वे कब दौड़ते हैं?", 3),
        ("उन्होंने कौन सी किताब खरीदी?", 4),
        ("दादाजी किस गाँव में रहते हैं?", 5),
        ("वे कौन सा वाद्य बजाते हैं, सितार?", 6),
        ("रिपोर्ट कब जमा करनी है?", 7),
    ],
    "zh": [
        ("他们在哪个大学学习？", 0),
        ("姐姐是做什么工作的，医生吗？", 1),
        ("有什么不吃的东西？火锅呢？", 2),
        ("什么时候去跑步？", 3),
        ("打算去哪里旅游？", 4),
        ("爷爷奶奶住在哪里？", 5),
        ("在学什么乐器，钢琴吗？", 6),
        ("季度报告什么时候提交？", 7),
    ],
    "ja": [
        ("大学で何を勉強していますか", 0),
        ("お姉さんはどこで働いていますか", 1),
        ("苦手な食べ物はありますか、寿司は", 2),
        ("いつジョギングをしますか", 3),
        ("旅行の予定はありますか", 4),
        ("祖父母はどこに住んでいますか", 5),
        ("何か楽器を習っていますか、ギターとか", 6),
        ("報告書はいつまでに提出しますか", 7),
    ],
}

NAMES = {"en": "English", "es": "Spanish", "hi": "Hindi", "zh": "Chinese", "ja": "Japanese"}
