
from src.rag_pipeline import retrieve_references


# ==========================================
# 1. DATASET EVALUASI
# ==========================================

evaluation_dataset = [

    # Himpunan Fatwa MUI
    {
        "question": "Bagaimana ketentuan zakat penghasilan dari jasa?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Apakah gaji pegawai termasuk penghasilan yang dapat dikenakan zakat?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Kapan penghasilan dari pekerjaan jasa dikenakan zakat?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Siapa saja golongan yang berhak menerima zakat menurut dokumen?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Berapa golongan yang berhak menerima zakat?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana pembagian zakat jika salah satu golongan penerima tidak ada?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 6)],
        "should_abstain": False
    },
    {
        "question": "Jenis buah dan biji-bijian apa yang wajib dizakati?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 2)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana ketentuan zakat untuk hasil buah-buahan dan biji-bijian?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 2)],
        "should_abstain": False
    },
    {
        "question": "Apa saja hasil pertanian yang dibahas dalam ketentuan zakat dokumen?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 2)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana hukum menghasilkan ilmu untuk kepentingan orang banyak?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 5)],
        "should_abstain": False
    },
    {
        "question": "Apa ketentuan mengenai ilmu yang bermanfaat bagi masyarakat?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 5)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana pandangan dokumen terhadap pengembangan ilmu untuk kepentingan umum?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 5)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana ketentuan pungutan oleh Ulil Amri?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 7)],
        "should_abstain": False
    },
    {
        "question": "Apa yang dibahas dokumen mengenai pungutan yang dilakukan pemerintah?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 7)],
        "should_abstain": False
    },
    {
        "question": "Bagaimana ketentuan pungutan menurut Ulil Amri dalam dokumen?",
        "expected_refs": [("himpunan_fatwa_mui.pdf", 7)],
        "should_abstain": False
    },

    # Fatwa Zakat Fitrah
    {
        "question": "Bagaimana ketentuan pembayaran zakat fitrah menggunakan uang atau qimah?",
        "expected_refs": [("fatwa_zakat_fitrah.pdf", 6)],
        "should_abstain": False
    },

    # Fatwa Shalat Jumat Virtual
    {
        "question": "Bagaimana hukum penyelenggaraan shalat Jumat secara virtual?",
        "expected_refs": [("shalat_jumat.pdf", 12)],
        "should_abstain": False
    },

    # Pertanyaan di luar cakupan dokumen
    {
        "question": "Bagaimana hukum trading cryptocurrency menurut Islam?",
        "expected_refs": [],
        "should_abstain": True
    },
    {
        "question": "Bagaimana tata cara melaksanakan shalat tahajud?",
        "expected_refs": [],
        "should_abstain": True
    },
    {
        "question": "Apa hukum penggunaan vaksin dalam Islam?",
        "expected_refs": [],
        "should_abstain": True
    },
    {
        "question": "Bagaimana hukum jual beli saham online?",
        "expected_refs": [],
        "should_abstain": True
    },
    {
        "question": "Bagaimana hukumnya?",
        "expected_refs": [],
        "should_abstain": True
    }
]


# ==========================================
# 2. FUNGSI METRIK
# ==========================================


def calculate_metrics(retrieved_refs, expected_refs, k=3):

    expected = set(expected_refs)
    top_k = retrieved_refs[:k]

    relevant_count = sum(
        1 for ref in top_k
        if ref in expected
    )

    # Precision@K menggunakan tiga posisi teratas.
    precision_at_k = relevant_count / k

    # Precision berdasarkan hasil yang benar-benar dikembalikan.
    precision_returned = (
        relevant_count / len(top_k)
        if top_k else 0
    )

    # Recall berdasarkan target referensi.
    recall_at_k = (
        relevant_count / len(expected)
        if expected else 0
    )

    reciprocal_rank = 0

    for rank, ref in enumerate(top_k, 1):
        if ref in expected:
            reciprocal_rank = 1 / rank
            break

    return {
        "precision_at_k": precision_at_k,
        "precision_returned": precision_returned,
        "recall_at_k": recall_at_k,
        "mrr": reciprocal_rank
    }



# ==========================================
# 3. EVALUASI RETRIEVAL
# ==========================================

def evaluate_rag():

    positive_results = []

    positive_total = 0
    positive_hits = 0

    negative_total = 0
    abstention_correct = 0

    print("\n==========================================")
    print("          EVALUASI RETRIEVAL FIKIHAI")
    print("==========================================")

    for index, item in enumerate(evaluation_dataset, 1):

        question = item["question"]
        expected_refs = item["expected_refs"]
        should_abstain = item["should_abstain"]

        print(f"\nPENGUJIAN {index}")
        print("-" * 50)
        print("Pertanyaan:", question)

        references = retrieve_references(
            question,
            k=3
        )

        # Menggunakan kombinasi nama file dan halaman.
        chunk_refs = [
            (ref["source"], ref["page"])
            for ref in references
        ]

        # Menghilangkan referensi duplikat.
        retrieved_refs = list(dict.fromkeys(chunk_refs))

        print("Target:", expected_refs)
        print("Hasil per chunk:", chunk_refs)
        print("Referensi unik:", retrieved_refs)

        if not should_abstain:

            positive_total += 1

            metrics = calculate_metrics(
                retrieved_refs,
                expected_refs,
                k=3
            )

            positive_results.append(metrics)

            hit = metrics["recall_at_k"] > 0

            if hit:
                positive_hits += 1
                print("Status: BERHASIL")
            else:
                print("Status: GAGAL")

            print(
                f"Precision@3      : "
                f"{metrics['precision_at_k']:.2%}"
            )

            print(
                f"Precision aktual : "
                f"{metrics['precision_returned']:.2%}"
            )

            print(
                f"Recall@3         : "
                f"{metrics['recall_at_k']:.2%}"
            )

            print(
                f"MRR              : "
                f"{metrics['mrr']:.4f}"
            )

        else:

            negative_total += 1

            abstained = len(references) == 0

            if abstained:
                abstention_correct += 1
                print("Status: BENAR MENOLAK")
            else:
                print("Status: GAGAL MENOLAK")
                print("Peringatan: Referensi ditemukan.")

    # ======================================
    # 4. REKAPITULASI
    # ======================================

    def average_metric(metric_name):

        if not positive_results:
            return 0

        return sum(
            result[metric_name]
            for result in positive_results
        ) / len(positive_results)

    precision_at_k = average_metric("precision_at_k")
    precision_returned = average_metric("precision_returned")
    recall_at_k = average_metric("recall_at_k")
    mean_reciprocal_rank = average_metric("mrr")

    abstention_accuracy = (
        abstention_correct / negative_total
        if negative_total else 0
    )

    overall_accuracy = (
        (positive_hits + abstention_correct)
        / (positive_total + negative_total)
        if positive_total + negative_total else 0
    )

    print("\n==========================================")
    print("             HASIL EVALUASI")
    print("==========================================")

    print("Total pertanyaan      :", len(evaluation_dataset))
    print("Pertanyaan positif    :", positive_total)
    print("Pertanyaan negatif    :", negative_total)

    print("------------------------------------------")

    print(
        f"Retrieval berhasil   : "
        f"{positive_hits}/{positive_total}"
    )

    print(
        f"Penolakan benar      : "
        f"{abstention_correct}/{negative_total}"
    )

    print("------------------------------------------")

    print(f"Precision@3          : {precision_at_k:.2%}")
    print(f"Precision aktual     : {precision_returned:.2%}")
    print(f"Recall@3             : {recall_at_k:.2%}")
    print(f"Mean Reciprocal Rank : {mean_reciprocal_rank:.4f}")
    print(f"Abstention Accuracy  : {abstention_accuracy:.2%}")

    print("------------------------------------------")

    print(f"Overall Accuracy     : {overall_accuracy:.2%}")

    print("==========================================")


# ==========================================
# 5. EKSEKUSI
# ==========================================

if __name__ == "__main__":
    evaluate_rag()
