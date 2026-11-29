import re
import random

# 定义规则库:模式(正则表达式) -> 响应模板列表
gender = ""
age = ""
carrer = ""

# 只根据用户明确提供的信息更新；未提及时保留之前的值。
profile_patterns = {
    "gender": [
        r"\b(?:my gender is|gender\s*[:=])\s*(male|female|man|woman|boy|girl|non[- ]binary)\b",
        r"\b(?:I am|I'm)\s+(?:a\s+)?(male|female|man|woman|boy|girl|non[- ]binary)\b",
        r"(?:我的性别是|性别\s*[:：=]|我是)\s*(男性|女性|男生|女生|男人|女人|男|女|非二元)",
    ],
    "age": [
        r"\b(?:I am|I'm|my age is|age\s*[:=])\s*(\d{1,3})\b",
        r"\b(\d{1,3})\s*(?:years? old|years? of age)\b",
        r"(?:我今年|我|年龄\s*[:：=]?)\s*(\d{1,3})\s*岁",
    ],
    "carrer": [
        r"\b(?:I work as|my job is|my career is|career\s*[:=]|carrer\s*[:=])\s*(?:an?\s+)?(.+?)(?=[,.!?;\n]|\s+and\b|$)",
        r"\b(?:I am|I'm)\s+an?\s+(teacher|student|doctor|nurse|engineer|programmer|developer|designer|lawyer|accountant|driver|chef|writer|artist|manager|scientist)\b",
        r"(?:我的职业是|我的工作是|职业\s*[:：=])\s*(.+?)(?=[，。！？；,.!?;\n]|$)",
        r"我是(?:一名|一个)?\s*(老师|教师|学生|医生|护士|工程师|程序员|设计师|律师|会计|司机|厨师|作家|经理|科学家)",
    ],
}


def extract_profile(text):
    """从中英文自我介绍中提取性别、年龄和职业，返回本次识别的字段。"""
    global gender, age, carrer
    extracted = {}
    for field, patterns in profile_patterns.items():
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                if field == "age" and not 0 <= int(value) <= 120:
                    continue
                extracted[field] = value
                break

    gender = extracted.get("gender", gender)
    age = extracted.get("age", age)
    carrer = extracted.get("carrer", carrer)
    return extracted

rules = {
    r'I need (.*)': [
        "Why do you need {0}?",
        "Would it really help you to get {0}?",
        "Are you sure you need {0}?"
    ],
    r'Why don\'t you (.*)\?': [
        "Do you really think I don't {0}?",
        "Perhaps eventually I will {0}.",
        "Do you really want me to {0}?"
    ],
    r'I like (.*)': [
        "Why do you like {0}?",
        "Tell me your favourite {0}?",
        "Do you really like {0}?"
    ],


    r'Why can\'t I (.*)\?': [
        "Do you think you should be able to {0}?",
        "If you could {0}, what would you do?",
        "I don't know -- why can't you {0}?"
    ],
    r'I am (.*)': [
        "Did you come to me because you are {0}?",
        "How long have you been {0}?",
        "How do you feel about being {0}?"
    ],
    r'.* mother .*': [
        "Tell me more about your mother.",
        "What was your relationship with your mother like?",
        "How do you feel about your mother?"
    ],
    r'.* father .*': [
        "Tell me more about your father.",
        "How did your father make you feel?",
        "What has your father taught you?"
    ],
    r'.*': [
        "Please tell me more.",
        "Let's change focus a bit... Tell me about your family.",
        "Can you elaborate on that?"
    ]
}

# 定义代词转换规则
pronoun_swap = {
    "i": "you", "you": "i", "me": "you", "my": "your",
    "am": "are", "are": "am", "was": "were", "i'd": "you would",
    "i've": "you have", "i'll": "you will", "yours": "mine",
    "mine": "yours"
}


def swap_pronouns(phrase):
    """
    对输入短语中的代词进行第一/第二人称转换
    """
    words = phrase.lower().split()
    swapped_words = [pronoun_swap.get(word, word) for word in words]
    return " ".join(swapped_words)


def recall_profile(text):
    """在信息查询或相关话题中引用本次会话已保存的信息。"""
    chinese = bool(re.search(r"[\u4e00-\u9fff]", text))
    fields = [
        ("gender", gender, "性别", r"\bgender\b|性别"),
        ("age", age, "年龄", r"\bage\b|how old|年龄|几岁|多大"),
        ("carrer", carrer, "职业", r"\b(?:job|career|carrer|profession|work)\b|职业|工作"),
    ]
    summary_requested = bool(re.search(
        r"\b(?:remember|know)\b.*\b(?:me|about me|my (?:profile|information))\b"
        r"|\bmy (?:profile|information)\b|记得.*我|我的信息|个人信息",
        text, re.IGNORECASE,
    ))
    question = bool(re.search(
        r"\b(?:what|how old|remember|know)\b|[?？]|什么|几岁|多大|记得",
        text, re.IGNORECASE,
    ))
    selected = [
        (key, value, label)
        for key, value, label, pattern in fields
        if summary_requested or re.search(pattern, text, re.IGNORECASE)
    ]
    if summary_requested or (question and selected):
        if chinese:
            details = "，".join(
                f"{label}：{value or '尚未提供'}" for _, value, label in selected
            )
            return f"我记得你目前提供的信息是：{details}。"
        details = "; ".join(
            f"{key}: {value or 'not provided yet'}" for key, value, _ in selected
        )
        return f"Here is what you have told me: {details}."

    # 普通聊天只引用相关且已知的字段，避免每次都重复全部信息。
    for key, value, label in selected:
        if value:
            if chinese:
                return f"你之前提到你的{label}是{value}。这与你现在的感受有什么联系？"
            return (
                f"You mentioned your {key} is {value}. "
                "How does that relate to what you are feeling now?"
            )
    return None


def respond(user_input):
    """
    根据规则库生成响应
    """
    extract_profile(user_input)
    remembered_response = recall_profile(user_input)
    if remembered_response:
        return remembered_response
    for pattern, responses in rules.items():
        match = re.search(pattern, user_input, re.IGNORECASE)
        if match:
            # 捕获匹配到的部分
            captured_group = match.group(1) if match.groups() else ''
            # 进行代词转换
            swapped_group = swap_pronouns(captured_group)
            # 从模板中随机选择一个并格式化
            response = random.choice(responses).format(swapped_group)
            return response
    # 如果没有匹配任何特定规则，使用最后的通配符规则
    return random.choice(rules[r'.*'])


# 主聊天循环
if __name__ == '__main__':
    print("Therapist: Hello! How can I help you today?")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["quit", "exit", "bye"]:
            print("Therapist: Goodbye. It was nice talking to you.")
            break
        response = respond(user_input)
        print(f"Therapist: {response}")
