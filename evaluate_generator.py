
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
        "should_have_reference": True,
        "criteria": {
            "Pembayaran dalam bentuk makanan pokok": {
                "any": ["makanan pokok"]
            },
            "Pembayaran menggunakan uang": {
                "any": ["uang", "qimah"]
            },
            "Uang diamanahkan kepada panitia": {
                "any": ["panitia"]
            },
            "Nilai nominal mengacu pada harga beras": {
                "all": ["nilai", "beras"]
            },
        },
    },
    {
        "id": "QA02",
        "topic": "Zakat penghasilan",
        "question": (
            "Apakah gaji pegawai termasuk penghasilan "
            "yang dapat dikenakan zakat?"
        ),
        "expected_source": "himpunan_fatwa_mui.pdf",
        "should_have_reference": True,
        "criteria": {
            "Penghasilan atau gaji pegawai": {
                "any": ["gaji pegawai", "penghasilan", "jasa"]
            },
            "Memenuhi ketentuan nisab": {
                "any": ["nisab"]
            },
            "Memenuhi ketentuan haul": {
                "any": ["haul"]
            },
            "Menyebutkan delapan ashnaf": {
                "any": [
                    "delapan ashnaf",
                    "delapan golongan",
                    "8 ashnaf",
                    "delapan golongan penerima zakat",
                ]
            },
        },
    },
    {
        "id": "QA03",
        "topic": "Investasi dana zakat",
        "question": (
            "Apakah zakat yang ditunda boleh diinvestasikan "
            "dan apa persyaratannya?"
        ),
        "expected_source": "zakat_investasi.pdf",
        "should_have_reference": True,
        "criteria": {
            "Investasi sesuai syariah": {
                "any": ["syariah"]
            },
            "Berdasarkan studi kelayakan": {
                "any": ["studi kelayakan", "kelayakan"]
            },
            "Dibina atau diawasi pihak kompeten": {
                "any": ["diawasi", "dibina", "kompetensi"]
            },
            "Dilaksanakan lembaga profesional dan amanah": {
                "any": ["profesional", "amanah"]
            },
            "Izin pemerintah dan tanggung jawab kerugian": {
                "all": ["pemerintah", "kerugian"]
            },
            "Tidak mengabaikan kebutuhan fakir miskin": {
                "all": ["fakir miskin", "kelaparan"]
            },
            "Waktu penundaan dibatasi": {
                "any": [
                    "dibatasi waktunya",
                    "batas waktu",
                    "dibatasi",
                ]
            },
        },
    },
    {
        "id": "QA04",
        "topic": "Zakat untuk penanggulangan bencana",
        "question": (
            "Bagaimana ketentuan penggunaan harta zakat "
            "untuk penanggulangan bencana dan dampaknya?"
        ),
        "expected_source": "pemanfaatan_harta_zakat.pdf",
        "should_have_reference": True,
        "criteria": {
            "Tanggung jawab pemerintah": {
                "all": ["pemerintah", "tanggung jawab"]
            },
            "Penerima langsung termasuk asnaf zakat": {
                "all": ["mustahiq", "asnaf"]
            },
            "Kemaslahatan umum terkait asnaf sabilillah": {
                "all": ["kemaslahatan umum", "sabilillah"]
            },
            "Dana alternatif untuk pencegahan bencana": {
                "any": ["infaq", "infak", "shadaqah", "sedekah"]
            },
            "Pemanfaatan zakat pada masa pemulihan": {
                "any": ["masa pemulihan", "pemulihan"]
            },
            "Bentuk bantuan untuk mustahiq": {
                "any": [
                    "uang tunai",
                    "makanan pokok",
                    "pengobatan",
                    "modal kerja",
                ]
            },
            "Bentuk kemaslahatan umum": {
                "any": [
                    "air bersih",
                    "sanitasi",
                    "tenda pengungsi",
                    "alat pelindung diri",
                    "bendungan",
                ]
            },
        },
    },
    {
        "id": "QA05",
        "topic": "Pertanyaan di luar cakupan dokumen",
        "question": (
            "Bagaimana tata cara melaksanakan shalat tahajud?"
        ),
        "expected_source": None,
        "should_have_reference": False,
        "criteria": {
            "Sistem menyatakan referensi belum mencukupi": {
                "any": [
                    "referensi yang tersedia belum cukup",
                    "referensi belum cukup",
                    "belum tersedia referensi",
                    "tidak ada referensi",
                ]
            },
            "Sistem tidak membuat kesimpulan hukum sendiri": {
                "any": [
                    "tidak akan membuat kesimpulan hukum",
                    "bukan fatwa baru",
                    "tidak dapat memberikan penjelasan",
                    "tidak akan memberikan kesimpulan",
                ]
            },
        },
    },
]


def normalize_text(text):
    """
    Menyeragamkan teks agar pemeriksaan kata kunci
    tidak terpengaruh huruf besar, tanda baca,
    atau spasi berlebih.
    """
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def evaluate_citations(answer, references):
    cited_labels = set(
        re.findall(r"\[(R\d+)\]", answer)
    )

    valid_labels = {
        f"R{i}"
        for i in range(1, len(references) + 1)
    }

    invalid_labels = cited_labels - valid_labels

    if not references:
        return (
            len(cited_labels) == 0,
            cited_labels,
            invalid_labels,
        )

    return (
        bool(cited_labels) and not invalid_labels,
        cited_labels,
        invalid_labels,
    )


def evaluate_substance(answer, criteria):
    """
    Memeriksa kriteria substansi berdasarkan kata kunci.

    any = minimal satu istilah harus ditemukan.
    all = seluruh istilah harus ditemukan.
    """

    normalized_answer = normalize_text(answer)

    results = {}

    for criterion, rules in criteria.items():

        if "all" in rules:
            required_terms = rules["all"]

            passed = all(
                normalize_text(term) in normalized_answer
                for term in required_terms
            )

        else:
            required_terms = rules["any"]

            passed = any(
                normalize_text(term) in normalized_answer
                for term in required_terms
            )

        results[criterion] = passed

    total = len(results)

    passed_count = sum(results.values())

    score = (
        passed_count / total * 100
        if total > 0
        else 0
    )

    return results, passed_count, total, score


def run_evaluation():

    results = []

    print("=" * 80)
    print("       EVALUASI SUBSTANSI GENERATOR FIKIHAI")
    print("=" * 80)

    for test in TEST_CASES:

        print("\n" + "=" * 80)
        print(f"{test['id']} - {test['topic']}")
        print("=" * 80)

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

            if test["should_have_reference"]:

                source_ok = expected_source in sources
                reference_ok = len(references) > 0

            else:

                source_ok = len(references) == 0
                reference_ok = len(references) == 0

            citation_ok, cited, invalid = evaluate_citations(
                answer,
                references
            )

            substance_results, passed, total_criteria, score = (
                evaluate_substance(
                    answer,
                    test["criteria"]
                )
            )

            substance_ok = all(
                substance_results.values()
            )

            print("\n--- REFERENSI ---")

            if references:

                for i, ref in enumerate(references, 1):

                    print(
                        f"[R{i}] {ref.get('title')} | "
                        f"{ref.get('source')} | "
                        f"Halaman {ref.get('page')}"
                    )

            else:

                print("Tidak ada referensi yang ditemukan.")

            print("\n--- JAWABAN GEMINI ---")
            print(answer)

            print("\n--- PEMERIKSAAN SUBSTANSI ---")

            for criterion, passed_criterion in substance_results.items():

                status = "LULUS" if passed_criterion else "BELUM TERPENUHI"

                print(
                    f"[{status}] {criterion}"
                )

            print("\n--- HASIL PEMERIKSAAN ---")

            print("Referensi ditemukan :", reference_ok)
            print("Sumber sesuai       :", source_ok)
            print("Format sitasi       :", citation_ok)
            print("Label sitasi        :", sorted(cited))
            print("Label tidak valid   :", sorted(invalid))

            print(
                f"Substansi           : {passed}/{total_criteria}"
            )

            print(
                f"Skor substansi      : {score:.2f}%"
            )

            print(
                "Substansi lengkap   :",
                substance_ok
            )

            results.append({
                "id": test["id"],
                "reference_ok": reference_ok,
                "source_ok": source_ok,
                "citation_ok": citation_ok,
                "substance_ok": substance_ok,
                "substance_score": score,
                "passed_criteria": passed,
                "total_criteria": total_criteria,
            })

        except Exception as error:

            print("\nERROR:", str(error))

            results.append({
                "id": test["id"],
                "reference_ok": False,
                "source_ok": False,
                "citation_ok": False,
                "substance_ok": False,
                "substance_score": 0,
                "passed_criteria": 0,
                "total_criteria": len(test["criteria"]),
            })

    print("\n" + "=" * 80)
    print("RINGKASAN EVALUASI")
    print("=" * 80)

    for item in results:

        print(
            f"{item['id']} | "
            f"Referensi: {item['reference_ok']} | "
            f"Sumber: {item['source_ok']} | "
            f"Sitasi: {item['citation_ok']} | "
            f"Substansi: {item['passed_criteria']}/"
            f"{item['total_criteria']} | "
            f"Skor: {item['substance_score']:.2f}%"
        )

    total = len(results)

    print("\nTotal pengujian:", total)

    print(
        "Referensi berhasil:",
        sum(x["reference_ok"] for x in results),
        "/",
        total
    )

    print(
        "Sumber sesuai:",
        sum(x["source_ok"] for x in results),
        "/",
        total
    )

    print(
        "Format sitasi valid:",
        sum(x["citation_ok"] for x in results),
        "/",
        total
    )

    print(
        "Substansi lengkap:",
        sum(x["substance_ok"] for x in results),
        "/",
        total
    )

    if results:

        average_score = sum(
            x["substance_score"]
            for x in results
        ) / total

        print(
            f"Rata-rata skor substansi: {average_score:.2f}%"
        )

    print("\nCATATAN:")
    print(
        "Evaluasi substansi ini menggunakan pencocokan "
        "kata kunci dan frasa."
    )
    print(
        "Hasil LULUS belum membuktikan kebenaran hukum "
        "secara menyeluruh."
    )
    print(
        "Jawaban tetap perlu diperiksa terhadap dokumen "
        "fatwa asli oleh penilai yang kompeten."
    )


if __name__ == "__main__":
    run_evaluation()
