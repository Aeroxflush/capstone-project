from flask import abort
import numpy as np
import pandas as pd
from config import DATASET_PATH

CSV_NAME = DATASET_PATH


class BAMBSODDiagnosis:

    def reload(self):
        self.__init__(DATASET_PATH)

    def __init__(self, DATASET_PATH):
        # Load dataset
        self.df = pd.read_csv(DATASET_PATH, sep=";")
        self.df["Stop_Code"] = self.df["Stop_Code"].astype(str).str.strip()

        # Get gejala columns
        self.gejala_cols = [col for col in self.df.columns if col.startswith("Gejala_")]

        # Prepare training data
        self.X = np.where(
            self.df[self.gejala_cols].values == 0, -1, 1
        )  # Bipolar encoding

        # Prepare output patterns
        self.labels = sorted(self.df["Kode_Penyebab"].unique())
        self.output_patterns = {}

        for i, label in enumerate(self.labels):
            pattern = np.full(len(self.labels), -1)
            pattern[i] = 1
            self.output_patterns[label] = pattern

        self.Y = np.array(
            [self.output_patterns[kode] for kode in self.df["Kode_Penyebab"]]
        )

        # Train BAM
        self.W = self._train_bam()

        # Build label info
        self.label_info = self._build_label_info()

    def _train_bam(self):
        """Train BAM weight matrix"""
        W = np.zeros((self.X.shape[1], self.Y.shape[1]))
        for i in range(len(self.X)):
            W += np.outer(self.X[i], self.Y[i])
        return W

    def _build_label_info(self):
        """Build label information dictionary"""
        label_info = {}
        for label in self.labels:
            label_data = self.df[self.df["Kode_Penyebab"] == label].iloc[0]
            label_info[label] = {
                "penyebab": label_data["Penyebab"],
                "tingkat_keparahan": label_data["Tingkat_Keparahan"],
                "deskripsi": label_data["Deskripsi"],
                "solusi": label_data["Solusi"],
            }
        return label_info

    def _bam_recall(self, gejala_input):
        """BAM recall function"""
        x = np.where(np.array(gejala_input) == 0, -1, 1)
        y_raw = np.dot(x, self.W)
        y_pred = np.where(y_raw >= 0, 1, -1)
        return y_pred

    def _find_best_match(self, y_pred):
        """Find best matching output pattern"""
        best_match = None
        best_score = -1

        for label, pattern in self.output_patterns.items():
            score = np.sum(y_pred == pattern)
            if score > best_score:
                best_match = label
                best_score = score

        confidence = (best_score / len(pattern)) * 100
        return best_match, confidence

    def diagnose_from_bsod_code(self, bsod_code):
        """Diagnose from BSOD stop code"""
        result = self.df[self.df["Stop_Code"] == bsod_code]

        if len(result) > 0:
            gejala = result[self.gejala_cols].values[0].tolist()
            return self.diagnose_from_gejala(gejala)
        else:
            return {
                "kode_penyebab": "NOT_FOUND",
                "penyebab": "Kode BSOD tidak dikenali",
                "tingkat_keparahan": "Unknown",
                "deskripsi": f'Kode BSOD "{bsod_code}" tidak ditemukan dalam database.',
                "solusi": "Pastikan kode BSOD benar atau gunakan diagnosa berdasarkan gejala.",
                "confidence": 0,
            }

    def diagnose_from_gejala(self, gejala_list):
        """Diagnose from symptoms list"""
        if len(gejala_list) != len(self.gejala_cols):
            return {
                "kode_penyebab": "INVALID_INPUT",
                "penyebab": "Input gejala tidak valid",
                "tingkat_keparahan": "Unknown",
                "deskripsi": f"Jumlah gejala yang dimasukkan ({len(gejala_list)}) tidak sesuai dengan yang diharapkan ({len(self.gejala_cols)}).",
                "solusi": "Pastikan semua gejala diisi dengan benar.",
                "confidence": 0,
            }

        y_pred = self._bam_recall(gejala_list)
        predicted, confidence = self._find_best_match(y_pred)

        if predicted in self.label_info:
            result = {
                "kode_penyebab": predicted,
                "penyebab": self.label_info[predicted]["penyebab"],
                "tingkat_keparahan": self.label_info[predicted]["tingkat_keparahan"],
                "deskripsi": self.label_info[predicted]["deskripsi"],
                "solusi": self.label_info[predicted]["solusi"],
                "confidence": confidence,
            }
        else:
            result = {
                "kode_penyebab": "UNKNOWN",
                "penyebab": "Tidak dapat mendiagnosa",
                "tingkat_keparahan": "Unknown",
                "deskripsi": "Kombinasi gejala tidak dikenali sistem.",
                "solusi": "Konsultasi dengan teknisi komputer.",
                "confidence": confidence,
            }

        return result

    def get_gejala_list(self):
        """Get list of available symptoms"""
        return self.gejala_cols

    def validate_system(self):
        """Validate system accuracy on training data"""
        correct = 0
        total = len(self.df)
        results = []

        for i, row in self.df.iterrows():
            gejala = row[self.gejala_cols].values.tolist()
            expected = row["Kode_Penyebab"]
            result = self.diagnose_from_gejala(gejala)
            predicted = result["kode_penyebab"]

            status = predicted == expected
            if status:
                correct += 1

            results.append(
                {
                    "stop_code": row["Stop_Code"],
                    "expected": expected,
                    "predicted": predicted,
                    "confidence": result["confidence"],
                    "status": status,
                }
            )

        accuracy = (correct / total) * 100

        print("=== SYSTEM VALIDATION ===")
        for result in results:
            status_icon = "✓" if result["status"] else "✗"
            print(
                f"{status_icon} {result['stop_code']:35} -> Expected: {result['expected']}, Got: {result['predicted']} ({result['confidence']:.1f}%)"
            )

        print(f"\n Accuracy: {accuracy:.1f}%")
        return accuracy, results


# ===== TEST MODEL (JIKA JALANKAN FILE) =====
if __name__ == "__main__":
    # Initialize the system
    diagnosis_system = BAMBSODDiagnosis(CSV_NAME)

    # Validate system
    diagnosis_system.validate_system()

    print("\n" + "=" * 50)
    print("BSOD DIAGNOSIS SYSTEM READY!")
    print("=" * 50)

    # Example 1: Diagnose from BSOD code
    print("\n1. Diagnose from BSOD Code:")
    result1 = diagnosis_system.diagnose_from_bsod_code("MEMORY_MANAGEMENT")
    print(f"   Result: {result1['kode_penyebab']} - {result1['penyebab']}")
    print(f"   Confidence: {result1['confidence']:.1f}%")

    # Example 2: Diagnose from symptoms
    print("\n2. Diagnose from Symptoms:")
    # [Memory, Driver, Disk, Overheat, OS, Software, Hardware]
    gejala_input = [1, 0, 0, 0, 0, 0, 0]  # Only memory symptoms
    result2 = diagnosis_system.diagnose_from_gejala(gejala_input)
    print(f"   Input: {gejala_input}")
    print(f"   Result: {result2['kode_penyebab']} - {result2['penyebab']}")
    print(f"   Confidence: {result2['confidence']:.1f}%")

    # Example 3: Get available symptoms
    print(f"\n3. Available Symptoms: {diagnosis_system.get_gejala_list()}")


def confusion_matrix(self):
    labels = self.labels
    matrix = {l: {k: 0 for k in labels} for l in labels}

    for _, row in self.df.iterrows():
        gejala = row[self.gejala_cols].values.tolist()
        expected = row["Kode_Penyebab"]

        result = self.diagnose_from_gejala(gejala)
        predicted = result["kode_penyebab"]

        if predicted in labels:
            matrix[expected][predicted] += 1

    return matrix


def print_confusion_matrix(self):
    matrix = self.confusion_matrix()
    labels = self.labels

    print("\n=== CONFUSION MATRIX ===")
    header = "Actual\\Pred".ljust(12) + "".join(l.ljust(8) for l in labels)
    print(header)

    for actual in labels:
        row = actual.ljust(12)
        for predicted in labels:
            row += str(matrix[actual][predicted]).ljust(8)
        print(row)
