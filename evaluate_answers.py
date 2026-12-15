
# ==========================================
# EVALUASI KUALITAS JAWABAN FIKIHAI
# ==========================================

from src.fikih_generator import ask_fikih


TEST_CASES = [
    {
        "id": "QA01",
        "question": (
            "Bagaimana ketentuan pembayaran zakat fitrah "
            "menggunakan uang atau qimah?"
        ),
        "expected_keywords": [
            "zakat fitrah",
            "makanan pokok",
            "uang",
            "panitia",
            "mustahik",
        ],
        "expected_source": "fatwa_zakat_fitrah.pdf",
    },
    {
        "id": "QA02",
        "question": (
            "Bagaimana hukum penyelenggaraan shalat Jumat "
            "secara virtual?"
        ),
        "expected_keywords": [
            "shalat Jumat",
            "virtual",
            "tidak sah",
            "tempat",
        ],
        "expected_source": "shalat_jumat.pdf",
    },
    {
        "id": "QA03",
        "question": (
            "Bagaimana hukum penggunaan dana zakat "
            "untuk investasi?"
        ),
        "expected_keywords": [
            "zakat",
            "investasi",
            "istitsmar",
        ],
        "expected_source": "zakat_investasi.pdf",
    },
    {
        "id": "QA04",
        "question": (
            "Bagaimana pemanfaatan harta zakat "
            "untuk penanggulangan bencana?"
        ),
        "expected_keywords": [
            "zakat",
            "bencana",
            "pemanfaatan",
        ],
        "expected_source": "pemanfaatan_harta_zakat.pdf",
    },
    {
        "id": "QA05",
        "question": (
            "Bagaimana tata cara melaksanakan shalat tahajud?"
        ),
        "expected_keywords": [],
        "expected_source": None,
    },
]


def evaluate_answer(test_case, result):

    answer = result["answer"].lower()
    references = result["references"]

    expected_keywords = test_case["expected_keywords"]

    matched_keywords = [
        keyword
        for keyword in expected_keywords
        if keyword.lower() in answer
    ]

    if expected_keywords:
        keyword_score = (
            len(matched_keywords) / len(expected_keywords)
        ) * 100
    else:
        keyword_score = None

    retrieved_sources = [
        reference["source"]
        for reference in references
    ]

    if test_case["expected_source"] is None:
        source_correct = len(references) == 0
    else:
        source_correct = (
            test_case["expected_source"] in retrieved_sources
        )

    return {
        "keyword_score": keyword_score,
        "matched_keywords": matched_keywords,
        "retrieved_sources": retrieved_sources,
        "source_correct": source_correct,
        "reference_count": len(references),
    }


def main():

    print("=" * 65)
    print("             EVALUASI KUALITAS JAWABAN FIKIHAI")
    print("=" * 65)

    results_summary = []

    for test_case in TEST_CASES:

        print("\n" + "=" * 65)
        print(f" PENGUJIAN {test_case['id']}")
        print("=" * 65)

        print("Pertanyaan:")
        print(test_case["question"])

        result = ask_fikih(test_case["question"])

        evaluation = evaluate_answer(test_case, result)

        print("\nJawaban AI:")
        print(result["answer"])

        print("\nEvaluasi:")
        print(
            "Kecocokan kata kunci:",
            (
                f"{evaluation['keyword_score']:.2f}%"
                if evaluation["keyword_score"] is not None
                else "Tidak berlaku"
            )
        )

        print(
            "Kata kunci ditemukan:",
            evaluation["matched_keywords"]
        )

        print(
            "Jumlah referensi:",
            evaluation["reference_count"]
        )

        print(
            "Sumber yang ditemukan:",
            evaluation["retrieved_sources"]
        )

        print(
            "Kesesuaian sumber:",
            "BENAR" if evaluation["source_correct"] else "PERLU DIPERIKSA"
        )

        results_summary.append(evaluation)

    print("\n" + "=" * 65)
    print("                 RINGKASAN EVALUASI")
    print("=" * 65)

    source_accuracy = (
        sum(item["source_correct"] for item in results_summary)
        / len(results_summary)
    ) * 100

    print(f"Akurasi kesesuaian sumber: {source_accuracy:.2f}%")

    scored_results = [
        item["keyword_score"]
        for item in results_summary
        if item["keyword_score"] is not None
    ]

    if scored_results:
        average_keyword_score = (
            sum(scored_results) / len(scored_results)
        )

        print(
            f"Rata-rata kecocokan kata kunci: "
            f"{average_keyword_score:.2f}%"
        )

    print("\nCatatan:")
    print(
        "Skor kata kunci hanya mengukur kemunculan istilah, "
        "bukan kebenaran hukum atau kesetiaan jawaban terhadap fatwa."
    )


if __name__ == "__main__":
    main()
