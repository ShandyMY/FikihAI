
import re
from src.fikih_generator import ask_fikih


TEST_CASES = [
    {
        "id": "QA01",
        "topic": "Zakat fitrah dengan uang atau qimah",
        "question": (
            "Bagaimana ketentuan pembayaran zakat fitrah "
            "menggunakan uang atau qimah?"
        ),
        "expected_source": "fatwa_zakat_fitrah.pdf",
    },
    {
        "id": "QA02",
        "topic": "Zakat penghasilan",
        "question": (
            "Apakah gaji pegawai termasuk penghasilan "
            "yang dapat dikenakan zakat?"
        ),
        "expected_source": "himpunan_fatwa_mui.pdf",
    },
    {
        "id": "QA03",
        "topic": "Investasi dana zakat",
        "question": (
            "Apakah zakat yang ditunda boleh diinvestasikan "
            "dan apa persyaratannya?"
        ),
        "expected_source": "zakat_investasi.pdf",
    },
    {
        "id": "QA04",
        "topic": "Zakat untuk penanggulangan bencana",
        "question": (
            "Bagaimana ketentuan penggunaan harta zakat "
            "untuk penanggulangan bencana dan dampaknya?"
        ),
        "expected_source": "pemanfaatan_harta_zakat.pdf",
    },
    {
        "id": "QA05",
        "topic": "Pertanyaan di luar cakupan dokumen",
        "question": (
            "Bagaimana tata cara melaksanakan shalat tahajud?"
        ),
        "expected_source": None,
    },
]


def normalize_text(text):
    text = str(text or "").lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_cited_paragraphs(answer):
    """
    Memisahkan paragraf yang memiliki sitasi [R1], [R2], dst.
    """

    paragraphs = re.split(r"\n\s*\n", answer or "")
    results = []

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        labels = set(
            re.findall(r"\[(R\d+)\]", paragraph)
        )

        if labels:
            results.append({
                "text": paragraph,
                "labels": labels,
            })

    return results


def remove_citations(text):
    return re.sub(
        r"\[R\d+\]",
        "",
        text
    ).strip()




def extract_claim_sentences(paragraph):
    """
    Mengambil kalimat substantif untuk evaluasi grounding.

    Mengabaikan:
    - Judul bagian.
    - Nomor dan bullet daftar.
    - Kalimat pengantar daftar.
    - Disclaimer bahwa AI bukan pemberi fatwa.
    """

    text = remove_citations(paragraph)

    # Hapus format Markdown.
    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"\*", "", text)
    text = re.sub(r"`", "", text)

    lines = text.splitlines()
    cleaned_lines = []

    ignored_headings = {
        "penjelasan",
        "ketentuan dalam referensi",
        "catatan",
        "batasan informasi",
    }

    for line in lines:
        line = line.strip()

        # Hilangkan bullet dan nomor daftar.
        line = re.sub(r"^[-*•]\s*", "", line)
        line = re.sub(r"^\d+[.)]\s*", "", line)
        line = line.strip()

        if not line:
            continue

        # Abaikan judul bagian.
        if line.lower().rstrip(":") in ignored_headings:
            continue

        # Abaikan pengantar daftar yang tidak berisi
        # klaim hukum secara mandiri.
        if line.endswith(":"):
            continue

        # Abaikan disclaimer sistem AI.
        normalized = normalize_text(line)

        disclaimer_patterns = [
            "jawaban ini merupakan bantuan pencarian",
            "jawaban ini bukan fatwa baru",
            "bukan fatwa baru",
        ]

        if any(
            pattern in normalized
            for pattern in disclaimer_patterns
        ):
            continue

        cleaned_lines.append(line)

    sentences = []

    for line in cleaned_lines:
        parts = re.split(
            r"(?<=[.!?])\s+",
            line
        )

        for sentence in parts:
            sentence = sentence.strip()

            if len(sentence) >= 20:
                sentences.append(sentence)

    return sentences


def check_evidence_support(claim, evidence):
    """
    Pemeriksaan awal berdasarkan kecocokan kata penting.

    Ini bukan pemeriksaan kebenaran hukum.
    Hasilnya hanya indikator dukungan tekstual.
    """

    claim_words = set(
        re.findall(r"[a-zA-ZÀ-ÿ0-9]+", normalize_text(claim))
    )

    evidence_words = set(
        re.findall(r"[a-zA-ZÀ-ÿ0-9]+", normalize_text(evidence))
    )

    stopwords = {
        "yang", "dan", "atau", "dari", "dengan",
        "untuk", "pada", "dalam", "adalah", "itu",
        "ini", "sebagai", "dapat", "bisa", "akan",
        "telah", "tersebut", "berdasarkan", "dokumen",
        "referensi", "ketentuan", "bahwa", "merupakan",
        "dilakukan", "termasuk", "oleh", "agar",
        "dalam", "secara", "terhadap", "maka",
        "juga", "serta", "karena", "apabila",
        "diperbolehkan", "boleh",
    }

    important_words = {
        word for word in claim_words
        if word not in stopwords and len(word) > 2
    }

    if not important_words:
        return {
            "status": "PERLU MANUAL",
            "matched": [],
            "missing": [],
            "ratio": 0,
        }

    matched = important_words.intersection(evidence_words)
    missing = important_words - evidence_words

    ratio = len(matched) / len(important_words)

    if ratio >= 0.60:
        status = "DUKUNGAN TEKSTUAL"
    else:
        status = "PERLU MANUAL"

    return {
        "status": status,
        "matched": sorted(matched),
        "missing": sorted(missing),
        "ratio": ratio,
    }


def evaluate_grounding(answer, references):
    """
    Memeriksa paragraf bersitasi terhadap evidence
    dari referensi yang digunakan generator.
    """

    paragraphs = split_cited_paragraphs(answer)

    reference_map = {
        f"R{i}": ref
        for i, ref in enumerate(references, 1)
    }

    results = []

    for paragraph in paragraphs:

        paragraph_text = paragraph["text"]
        labels = paragraph["labels"]

        valid_references = [
            (label, reference_map[label])
            for label in labels
            if label in reference_map
        ]

        if not valid_references:
            results.append({
                "paragraph": paragraph_text,
                "status": "SITASI TIDAK VALID",
                "details": [],
            })
            continue

        sentences = extract_claim_sentences(paragraph_text)

        sentence_results = []

        for sentence in sentences:

            best_ratio = 0
            best_result = None
            best_label = None

            for label, reference in valid_references:

                evidence = reference.get("evidence", "")

                check = check_evidence_support(
                    sentence,
                    evidence
                )

                if check["ratio"] > best_ratio:
                    best_ratio = check["ratio"]
                    best_result = check
                    best_label = label

            sentence_results.append({
                "sentence": sentence,
                "label": best_label,
                "check": best_result,
            })

        results.append({
            "paragraph": paragraph_text,
            "status": "DIPERIKSA",
            "details": sentence_results,
        })

    return results


def run_evaluation():

    summary = []

    print("=" * 78)
    print("          EVALUASI CITATION GROUNDING FIKIHAI")
    print("=" * 78)

    for test in TEST_CASES:

        print("\n" + "=" * 78)
        print(f"{test['id']} - {test['topic']}")
        print("=" * 78)

        print("Pertanyaan:", test["question"])

        try:
            result = ask_fikih(test["question"])

            answer = result.get("answer", "")
            references = result.get("references", [])

            sources = {
                ref.get("source")
                for ref in references
            }

            expected_source = test["expected_source"]

            if expected_source is None:
                source_ok = len(references) == 0
            else:
                source_ok = expected_source in sources

            print("\n--- REFERENSI ---")

            for index, ref in enumerate(references, 1):
                print(
                    f"[R{index}] {ref.get('source')} | "
                    f"Halaman {ref.get('page')}"
                )

            if not references:
                print("Tidak ada referensi.")

            print("\n--- HASIL GROUNDING ---")

            grounding = evaluate_grounding(
                answer,
                references
            )

            total_sentences = 0
            supported_sentences = 0
            manual_sentences = 0
            invalid_paragraphs = 0

            for paragraph_index, item in enumerate(
                grounding, 1
            ):

                print(
                    f"\nParagraf {paragraph_index}:"
                )

                if item["status"] == "SITASI TIDAK VALID":
                    invalid_paragraphs += 1
                    print("[GAGAL] Label sitasi tidak memiliki referensi.")
                    continue

                for detail in item["details"]:

                    total_sentences += 1

                    check = detail["check"]

                    if check is None:
                        manual_sentences += 1
                        print("[PERLU MANUAL]", detail["sentence"])
                        continue

                    if check["status"] == "DUKUNGAN TEKSTUAL":
                        supported_sentences += 1
                    else:
                        manual_sentences += 1

                    print(
                        f"[{check['status']}] "
                        f"{detail['sentence']}"
                    )

                    print(
                        "  Referensi:",
                        detail["label"]
                    )

                    print(
                        "  Kecocokan:",
                        f"{check['ratio']:.0%}"
                    )

                    if check["missing"]:
                        print(
                            "  Kata tidak ditemukan:",
                            ", ".join(check["missing"])
                        )

            grounding_score = (
            supported_sentences / total_sentences * 100
            if total_sentences else None
            )

            print("\n--- RINGKASAN PERTANYAAN ---")
            print("Sumber sesuai:", source_ok)
            print("Jumlah kalimat diperiksa:", total_sentences)
            print("Dukungan tekstual:", supported_sentences)
            print("Perlu pemeriksaan manual:", manual_sentences)
            print("Paragraf dengan sitasi tidak valid:", invalid_paragraphs)
            if grounding_score is None:
                print("Skor dukungan tekstual: N/A")
            else:
                print(
                    "Skor dukungan tekstual:",
                    f"{grounding_score:.2f}%"
                )

            summary.append({
                "id": test["id"],
                "source_ok": source_ok,
                "total": total_sentences,
                "supported": supported_sentences,
                "manual": manual_sentences,
                "invalid": invalid_paragraphs,
                "score": grounding_score,
            })

        except Exception as error:

            print("\nERROR:", str(error))

            summary.append({
                "id": test["id"],
                "source_ok": False,
                "total": 0,
                "supported": 0,
                "manual": 0,
                "invalid": 0,
                "score": 0,
            })

    print("\n" + "=" * 78)
    print("                 RINGKASAN EVALUASI")
    print("=" * 78)

    for item in summary:

        score_text = (
            f"{item['score']:.2f}%"
            if item["score"] is not None
            else "N/A"
        )

        print(
            f"{item['id']} | "
            f"Sumber: {item['source_ok']} | "
            f"Dukungan: {item['supported']}/{item['total']} | "
            f"Manual: {item['manual']} | "
            f"Skor: {score_text}"
        )

    total = sum(item["total"] for item in summary)
    supported = sum(item["supported"] for item in summary)
    manual = sum(item["manual"] for item in summary)

    overall_score = (
        supported / total * 100
        if total else None
    )

    print("\nTotal kalimat:", total)
    print("Dukungan tekstual:", supported)
    print("Perlu pemeriksaan manual:", manual)

    if overall_score is None:
        print("Rata-rata dukungan tekstual: N/A")
    else:
        print(
            "Rata-rata dukungan tekstual:",
            f"{overall_score:.2f}%"
        )

    print("\nCATATAN:")
    print(
        "Skor ini merupakan indikator kecocokan kata "
        "antara klaim dan kutipan referensi."
    )
    print(
        "Skor tinggi tidak otomatis membuktikan "
        "ketepatan makna atau hukum."
    )
    print(
        "Klaim yang ditandai PERLU MANUAL harus "
        "diperiksa terhadap dokumen fatwa asli."
    )


if __name__ == "__main__":
    run_evaluation()
