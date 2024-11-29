import unittest
import diarization_runner


class MyTestCase(unittest.TestCase):
    def test_single(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.25)
    def test_double(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(0,25,"child"),(75,100,"adult")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.5)
    def test_overlap(self):
        real_data = [(0,25,"child"),(25,50,"child"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.15)
    def test_overlap_2(self):
        real_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        predicted_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.1)
    def test_overlap_3(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(15,30,"child")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.1)
    def test_overlap_4(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(90,130,"adult")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 10/130)
    def test_overlap_5(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(0,25,"child"),(75,100,"adult")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0.5)
    def test_no_overlap(self):
        predicted_data = [(0,25,"child"),(25,50,"adult"),(50,75,"child"),(75,100,"adult")]
        real_data = [(90,130,"child")]
        percentage = diarization_runner.get_percent_overlap_2(real_data,predicted_data)
        self.assertEqual(percentage, 0)


if __name__ == '__main__':
    unittest.main()
