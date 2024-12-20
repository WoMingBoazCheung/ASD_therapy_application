import unittest
import diarization_runner

"""
Testing the scipts used to determine percentages in diarization_runner
"""
class MyTestCase(unittest.TestCase):
    def test_single(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.25)
    def test_double(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child"),(75,100,"adult")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.5)
    def test_overlap(self):
        real_data = [(0,25,"child"),(25,50,"child"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.15)
    def test_overlap_2(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.1)
    def test_overlap_3(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.1)
    def test_overlap_4(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(90,130,"adult")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 10/130)
    def test_overlap_5(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(0,25,"child"),(75,100,"adult")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0.5)
    def test_no_overlap(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(90,130,"child")]
        percentage = diarization_runner.get_percent_overlap(real_data, predicted_data)
        self.assertEqual(percentage, 0)

    def test_single_DE(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child")]
        percentage = diarization_runner.get_diarization_error_rate(real_data,predicted_data)
        self.assertEqual(percentage, 0.75)
    def test_double_DE(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child"),(75,100,"adult")]
        real_data = diarization_runner.add_silences_to_intervals(real_data)
        predicted_data = diarization_runner.add_silences_to_intervals(predicted_data)
        percentage = diarization_runner.get_diarization_error_rate(real_data,predicted_data)
        self.assertEqual(percentage, 0.5)
    def test_complex_DE(self):
        real_data = [(0,5,"child"), (5,9,"adult"), (10,14,"adult"),(14,15,"child"), (17,20,"child"), (22,25, "adult")]
        predicted_data = [(0,8,"child"), (11,15,"adult"), (17,21,"child"), (23,25,"adult")]
        real_data = diarization_runner.add_silences_to_intervals(real_data)
        predicted_data = diarization_runner.add_silences_to_intervals(predicted_data)
        percentage = diarization_runner.get_diarization_error_rate(real_data,predicted_data)
        self.assertEqual(percentage, 0.4)
    def test_silence_percent(self):
        real_data = [(0,5,"child"), (5,9,"adult"), (10,14,"adult"),(14,15,"child"), (17,20,"child"), (22,25, "adult")]
        predicted_data = [(0,8,"child"), (11,15,"adult"), (17,21,"child"), (23,25,"adult")]
        real_data = diarization_runner.add_silences_to_intervals(real_data)
        predicted_data = diarization_runner.add_silences_to_intervals(predicted_data)
        percentage = diarization_runner.get_silence_percent(real_data,predicted_data)
        self.assertEqual(percentage, 0.8)
    def test_single_silence(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(75,100,"adult")]
        predicted_data = [(0,25,"child")]
        real_data = diarization_runner.add_silences_to_intervals(real_data)
        predicted_data = diarization_runner.add_silences_to_intervals(predicted_data)
        percentage = diarization_runner.get_silence_percent(real_data,predicted_data)
        self.assertEqual(percentage, 1)
if __name__ == '__main__':
    unittest.main()
