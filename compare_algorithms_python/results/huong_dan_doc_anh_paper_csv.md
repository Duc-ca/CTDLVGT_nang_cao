# Hướng Dẫn Đọc Ảnh (CSV-Paper)

Tài liệu này giải thích cách xem từng loại hình trong bộ visualization sinh từ case.csv.

## Tổng quan

- Nguồn dữ liệu: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\Instance-and-case-master\case\case.csv
- Thư mục hình: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv
- Tổng số hình: 24

## Ý nghĩa từng loại hình

### 1) *_fig_clustering.png
- Mục đích: cho thấy phân bố vị trí khách hàng và các kho DD/PD trên bản đồ.
- Cách đọc nhanh:
  - Trục ngang: Kinh độ; trục dọc: Vĩ độ.
  - Đỉnh tam giác/ngôi sao là các kho; các điểm nhỏ là khách hàng.
  - Màu G1/G2/G3 thể hiện nhóm phục vụ.
- Ý nghĩa: nhìn được mật độ, cụm khách và khoảng cách tương đối giữa kho và khách.

### 2) *_fig_routes.png
- Mục đích: mô phỏng tuyến phục vụ cho từng nhóm khách hàng.
- Cách đọc nhanh:
  - Đường màu là tuyến di chuyển cho từng nhóm.
  - Điểm vuông/ngôi sao đánh dấu DD và PD.
- Ý nghĩa: đánh giá tuyến có bị vòng quá mức, cắt nhau nhiều hay phân bố hợp lý hay không.
- Lưu ý học thuật: đây là tuyến tái tạo từ CSV theo strategy đại diện của mỗi thuật toán.

### 3) *_fig_metrics.png
- Mục đích: tổng hợp chỉ số chính để so sánh dễ hiểu.
- Cột bao gồm: Quãng đường, Tổng giao, Tổng nhận, Số xe tối ưu.
- Đường đứt thể hiện TOC tối ưu suy ra từ dữ liệu.
- Ý nghĩa: hình này dùng để thuyết minh trade-off mục tiêu vận hành.

### 4) *_fig_overview.png
- Mục đích: một trang tổng hợp (a) phân cụm, (b) tuyến, (c) chỉ số.
- Ý nghĩa: dùng cho slide hoặc chèn trực tiếp vào báo cáo để trình bày một thuật toán.

## Các bước để giải thích khi thuyết trình

1. Bắt đầu từ hình clustering để mô tả bối cảnh dữ liệu (vị trí kho và mật độ khách).
2. Chuyển sang hình routes để giải thích logic chia nhóm và quãng đường di chuyển.
3. Kết thúc bằng hình metrics để rút ra nhận xét về chi phí và số xe tối ưu.
4. Dùng hình overview để tổng kết nhanh cho từng thuật toán.

## Danh sách hình theo thuật toán

### APANSGA-II
- Strategy mô phỏng: nearest_insert
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\apansga_ii\apansga_ii_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\apansga_ii\apansga_ii_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\apansga_ii\apansga_ii_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 1513.479; số xe tối ưu = 24; nguồn = suy ra từ case.csv (output thuật toán không tương thích cùng thang đo).
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\apansga_ii\apansga_ii_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

### MOACO
- Strategy mô phỏng: probabilistic
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moaco\moaco_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moaco\moaco_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moaco\moaco_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 2029.392; số xe tối ưu = 24; nguồn = suy ra từ case.csv.
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moaco\moaco_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

### MOGA
- Strategy mô phỏng: angular
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moga\moga_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moga\moga_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moga\moga_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 2091.738; số xe tối ưu = 24; nguồn = suy ra từ case.csv (output thuật toán không tương thích cùng thang đo).
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moga\moga_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

### MOPSO
- Strategy mô phỏng: sweep
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\mopso\mopso_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\mopso\mopso_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\mopso\mopso_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 1860.248; số xe tối ưu = 24; nguồn = suy ra từ case.csv (output thuật toán không tương thích cùng thang đo).
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\mopso\mopso_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

### MOEAD-TS
- Strategy mô phỏng: tabu_swap
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moead_ts\moead_ts_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moead_ts\moead_ts_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moead_ts\moead_ts_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 1512.923; số xe tối ưu = 24; nguồn = suy ra từ case.csv.
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moead_ts\moead_ts_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

### MOEA-Python
- Strategy mô phỏng: time_window
- Clustering: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moea_python\moea_python_fig_clustering.png
  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.
- Routes: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moea_python\moea_python_fig_routes.png
  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.
- Metrics: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moea_python\moea_python_fig_metrics.png
  - Chỉ số chính: TOC tối ưu = 2606.753; số xe tối ưu = 24; nguồn = suy ra từ case.csv (output thuật toán không tương thích cùng thang đo).
- Overview: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv\moea_python\moea_python_fig_overview.png
  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.

## Ghi chú về số xe tối ưu

- Trong bộ dữ liệu này, số xe không còn là phép ước lượng chia thô.
- Pipeline đang giải bài toán chia xe theo từng nhóm trách nhiệm gốc bằng CP-SAT với capacity = 130.
- Vì vậy, nếu thấy APANSGA-II ra 24 xe, đó là số xe tối ưu thật theo mô hình chia xe đang dùng trong pipeline này.