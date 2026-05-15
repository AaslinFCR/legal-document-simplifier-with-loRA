from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeItem:
    title: str
    text: str


FAMILY_LAW_KNOWLEDGE: list[KnowledgeItem] = [
    KnowledgeItem(
        "Hindu Marriage Act, 1955 - marriage and divorce",
        "The Hindu Marriage Act governs marriage, divorce, judicial separation, restitution of conjugal rights, and maintenance for Hindus, Buddhists, Jains, and Sikhs. Divorce grounds include cruelty, desertion, conversion, mental disorder, communicable disease, renunciation, and presumption of death. Mutual consent divorce is covered under Section 13B.",
    ),
    KnowledgeItem(
        "Special Marriage Act, 1954 - civil marriage",
        "The Special Marriage Act allows civil marriage regardless of religion. It also provides divorce and maintenance remedies. Parties generally need to satisfy age, monogamy, mental capacity, and prohibited relationship requirements.",
    ),
    KnowledgeItem(
        "Protection of Women from Domestic Violence Act, 2005",
        "The Domestic Violence Act provides civil remedies such as protection orders, residence orders, monetary relief, custody orders, and compensation orders for women facing physical, emotional, verbal, sexual, or economic abuse in a domestic relationship.",
    ),
    KnowledgeItem(
        "Maintenance under Section 125 CrPC",
        "Section 125 of the Code of Criminal Procedure provides a quick remedy for maintenance to wives, children, and parents who cannot maintain themselves, if the person with sufficient means neglects or refuses to maintain them.",
    ),
    KnowledgeItem(
        "Guardians and Wards Act, 1890 - child custody",
        "Custody and guardianship decisions focus on the welfare of the child. Courts may consider age, education, health, emotional bonds, stability, safety, and the child's preference where appropriate.",
    ),
    KnowledgeItem(
        "Family Courts Act, 1984",
        "Family Courts handle disputes relating to marriage, divorce, maintenance, custody, guardianship, legitimacy, and related family matters with an emphasis on settlement and speedy resolution.",
    ),
]


def knowledge_documents() -> list[str]:
    return [f"{item.title}: {item.text}" for item in FAMILY_LAW_KNOWLEDGE]
