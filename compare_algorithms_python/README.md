# Python Comparison Suite

Bo thu muc nay la pipeline rieng bang Python de ban:

1. Kiem tra va giai thich dau vao du lieu (`case.csv` va 30 file benchmark `.xlsx`).
2. Chay toan bo thuat toan va xuat bao cao so sanh cung mot mau.

## Cau truc da tach theo tung thuat toan

Moi thuat toan nam trong mot thu muc rieng de de quan ly:

- `algorithms/apansga2/`
- `algorithms/moaco/`
- `algorithms/moga/`
- `algorithms/mopso/`
- `algorithms/moead_ts/`
- `algorithms/moea_python/`

File `job.py` trong tung thu muc mo ta:

1. Duong dan chay.
2. Lenh chay.
3. File dau ra ky vong.

`algorithms/registry.py` gom tat ca job thanh danh sach de `compare_suite.py` chay tu dong.

## Cac file chinh

- `compare_suite.py`: script tong dieu phoi.
- `results/data_report.json`: bao cao du lieu dau vao.
- `results/paper_csv_viz_report.json`: danh sach hinh da sinh tu `case.csv`.
- `visualization/`: module sinh hinh tu dong tu cac output da co.
- `results/figures/`: noi luu toan bo hinh minh hoa.

Phan visualization hien tai uu tien che do CSV-paper cho bao cao luan van.

## Cach chay

Dung tu thu muc `Code_MD/compare_algorithms_python`:

```powershell
python compare_suite.py inspect-data
python compare_suite.py visualize-paper
python compare_suite.py all
```

Goi y:

- `inspect-data`: doc va kiem tra du lieu dau vao.
- `visualize-paper`: sinh bo hinh phong cach bai bao chi tu `case.csv` (6 kho + 220 khach), tach rieng cho tung thuat toan.
- `all`: chay toan bo luong tren theo thu tu `inspect-data -> visualize-paper`.

### Visualization tu CSV dau vao (giong format bai bao)

Lenh `visualize-paper` tao bo hinh tai `results/figures/paper_csv/`:

- Moi thuat toan co mot thu muc rieng (`apansga_ii`, `moaco`, `moga`, `mopso`, `moead_ts`, `moea_python`).
- Moi thuat toan sinh 4 hinh:
	- `<algo>_fig_clustering.png`: phan bo khach hang va 6 kho.
	- `<algo>_fig_routes.png`: tuyen phuc vu duoc tai tao tu CSV (theo strategy rieng cua thuat toan).
	- `<algo>_fig_metrics.png`: tong hop chi so (travel, delivery, pickup, vehicles, TOC tinh tu mo hinh CP-SAT).
	- `<algo>_fig_overview.png`: panel tong hop (a)-(b)-(c) va caption kieu `Fig.`.
- File `results/paper_csv_viz_report.json` luu danh sach toan bo hinh da tao.
- File `results/huong_dan_doc_anh_paper_csv.md` mo ta chi tiet cach doc tung loai hinh va y nghia.

### Y nghia hinh

- Cac hinh Pareto cho thay mat truoc loi giai cua tung thuat toan tren hai muc tieu.
- Hinh thoi gian chay giup nhan ra thuat toan nao nhanh hon trong benchmark.
- Hinh xep hang tong hop gom ca diem so va thu tu, phu hop de dua vao bao cao.
- Hinh so nghiem Pareto khong troi cho biet do phong phu cua tap loi giai khong bi tri phoi.

## Duong dan MATLAB

Mac dinh script dung:

`D:/PhanMemUngDung/MATLAB/bin/matlab.exe`

Neu khac may, set bien moi truong:

```powershell
$env:MATLAB_EXE = 'D:/YourPath/MATLAB/bin/matlab.exe'
python compare_suite.py run-all
```

## Giai thich du lieu dau vao

- `Instance-and-case-master/case/case.csv`: bo case thuc te (toa do kieu Chongqing, pickup/delivery, time windows).
- `Instance-and-case-master/Bench mark instances/*.xlsx`: bo benchmark de test/so sanh thuat toan.

Hai bo nay lien quan ve bai toan, nhung khong phai cung mot file goc.

## Thong tin phu thuoc

Neu chua co san, cai them cac thu vien sau de chay phan visualization:

```powershell
pip install -r requirements.txt
```
