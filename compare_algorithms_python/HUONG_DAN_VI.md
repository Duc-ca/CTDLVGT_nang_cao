# Huong dan tieng Viet cho bo code so sanh

## 1) Muc tieu

Thu muc nay duoc tach rieng de ban de quan ly:

1. Kiem tra du lieu dau vao.
2. Chay tat ca thuat toan bang mot lenh.
3. Xuat bao cao so sanh cung mot mau.

## 2) Cau truc quan trong

- compare_suite.py: script tong dieu phoi.
- algorithms/: moi thuat toan mot thu muc rieng.
- algorithms/*/job.py: mo ta lenh chay va file dau ra ky vong cua tung thuat toan.
- algorithms/registry.py: gom danh sach job de chay tu dong.
- results/: noi luu bao cao.

## 3) Du lieu dau vao

- case.csv: du lieu case thuc te (pickup, delivery, time windows).
- Bench mark instances/*.xlsx: bo benchmark de so sanh thuat toan.

Hai bo nay lien quan ve bai toan, nhung khong phai cung mot file goc.

## 4) Cach chay

Tai thu muc compare_algorithms_python:

1. python compare_suite.py inspect-data
2. python compare_suite.py run-all
3. python compare_suite.py all

## 5) Ket qua sau khi chay

- results/data_report.json: thong tin chi tiet ve case.csv va 30 file benchmark.
- results/run_report.json: log chi tiet moi thuat toan.
- results/run_report.csv: bang tong hop nhanh de so sanh.

## 6) Neu can doi duong dan MATLAB

Dat bien moi truong truoc khi chay:

$env:MATLAB_EXE = 'D:/YourPath/MATLAB/bin/matlab.exe'
