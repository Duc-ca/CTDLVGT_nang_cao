# 4. Cài Đặt Thực Nghiệm Và Đánh Giá

## 4.1 Môi trường và dữ liệu

Thực nghiệm được thực hiện trong workspace Python tại thư mục compare_algorithms_python.
Bộ dữ liệu sử dụng là file case.csv: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\Instance-and-case-master\case\case.csv.
Bài toán gồm 6 kho (DD/PD) và 220 khách hàng; mục tiêu là trực quan hóa và so sánh các chiến lược thuật toán trên cùng một ngữ cảnh dữ liệu.

## 4.2 Cấu hình pipeline

Pipeline chạy bằng lệnh: python compare_suite.py visualize-paper.
Đầu ra gồm 4 ảnh cho mỗi thuật toán: clustering, routes, metrics, overview.
Số xe tối ưu theo CSV được tính bằng mô hình CP-SAT (capacity = 130) và dùng làm baseline khi output thuật toán không cùng thang đo mục tiêu.

## 4.3 Kết quả định lượng

| Thuật toán | Strategy mô phỏng | TOC tối ưu | Số xe tối ưu | Nguồn chỉ số |
|---|---|---:|---:|---|
| APANSGA-II | nearest_insert | 1513.479 | 24 | suy ra từ case.csv (output thuật toán không tương thích cùng thang đo) |
| MOACO | probabilistic | 2029.392 | 24 | suy ra từ case.csv |
| MOGA | angular | 2091.738 | 24 | suy ra từ case.csv (output thuật toán không tương thích cùng thang đo) |
| MOPSO | sweep | 1860.248 | 24 | suy ra từ case.csv (output thuật toán không tương thích cùng thang đo) |
| MOEAD-TS | tabu_swap | 1512.923 | 24 | suy ra từ case.csv |
| MOEA-Python | time_window | 2606.753 | 24 | suy ra từ case.csv (output thuật toán không tương thích cùng thang đo) |

## 4.4 Đánh giá trực quan

- Nhóm ảnh clustering cho thấy cấu trúc không gian của khách hàng và tương quan vị trí với các kho DD/PD.
- Nhóm ảnh routes phản ánh cách mỗi strategy tạo tuyến phục vụ, từ đó ảnh hưởng đến quãng đường di chuyển.
- Nhóm ảnh metrics thể hiện đồng thời các chỉ số quãng đường, tổng giao/nhận, TOC và số xe để so sánh nhanh.
- Ảnh overview hỗ trợ trình bày một thuật toán trên một trang duy nhất, thuận tiện cho phần nhận xét tổng hợp.

## 4.5 Vị trí hình kết quả

Toàn bộ hình được lưu tại: C:\Users\Admin\OneDrive\Desktop\KY_II\Cau_truc_du_lieu_va_giai_thuat_nang_cao\De_Tai\Code_MD\compare_algorithms_python\results\figures\paper_csv
Danh sách đầy đủ các file ảnh đã sinh được lưu trong paper_csv_viz_report.json.