# Commit, push và xác nhận báo cáo · nhóm N53

Repo chung: `https://github.com/dai1504/K5-L2-DAY23-N53-CabinDataQC`. Thư mục gốc hiện tại của Nguyễn Đại là `/Users/dainguyen/AI_lab/lab23/K5-L2-DAY23-N53-CabinDataQC`; trong thư mục này có `TEAM.md`, `src/`, `ket-qua/`, `report/` và `docs/`. Chủ fork cần mời ba thành viên còn lại làm collaborator; mỗi người chấp nhận lời mời trên GitHub. Mỗi người dùng **tài khoản và bản clone riêng** để tên tác giả commit phản ánh đúng người thao tác. Các lệnh dưới đây chạy từ thư mục gốc repo. Thực hiện tuần tự để tránh xung đột trên `main`.

`local/` chứa Ô 5 và bốn gói ZIP bàn giao riêng, bị `.gitignore` bỏ qua. Không dùng ZIP để thay thế repo chung hoặc đưa Ô 5 vào commit.

## 1. Nguyễn Đại · 2A202603072 · đưa bản tích hợp lên fork

Trên máy đang chứa các thay đổi hiện tại:

```sh
git status --short
git config --local user.name "Nguyễn Đại"
git config --local user.email "EMAIL_GITHUB_CUA_DAI"
git add TEAM.md src/kiem_cabin.py tests/test_student_rules.py docs/huong-dan-git-nhom.md
git add ket-qua/report_CAB-B01.csv ket-qua/issue_list.csv ket-qua/prompt_ai.md
git add report/team/group_report.md report/team/*.md
git diff --cached --stat
git commit -m "Complete CAB-B01 QC report and group submission"
git pull --rebase origin main
git push origin main
```

Thay `EMAIL_GITHUB_CUA_DAI` bằng email đã xác minh hoặc email `noreply` của tài khoản GitHub trước khi commit. Nếu `git pull --rebase` báo conflict, xử lý và chạy lại report trước khi push. **Không dùng `git push --force`.** Sau bước này, report và bốn báo cáo cá nhân đã ở fork; các commit sau là xác nhận/chỉnh sửa cá nhân của từng thành viên.

## 2. Phan Thanh Hào · 2A202603165 · xác nhận phần DMS

Sau khi Nguyễn Đại đã push, dùng bản clone riêng (nếu chưa có: `git clone https://github.com/dai1504/K5-L2-DAY23-N53-CabinDataQC.git` rồi `cd K5-L2-DAY23-N53-CabinDataQC`). Kéo `main` mới nhất, đọc `report/team/2A202603165_PhanThanhHào.md`, I-012–I-017 và quy tắc DMS. Chỉ khi nội dung đúng với phần việc thực tế, thêm một câu xác nhận hoặc chỉnh lại chi tiết trong báo cáo của mình, rồi:

```sh
git config --local user.name "Phan Thanh Hào"
git config --local user.email "EMAIL_GITHUB_CUA_HAO"
git pull --ff-only origin main
nano "report/team/2A202603165_PhanThanhHào.md"
git diff -- "report/team/2A202603165_PhanThanhHào.md"
git add "report/team/2A202603165_PhanThanhHào.md"
git commit -m "Confirm DMS individual report"
git push origin main
```

## 3. Nguyễn Thanh Thản · 2A202603202 · xác nhận phần hồ sơ

Sau khi commit của Hào đã lên fork, dùng bản clone riêng (nếu chưa có: `git clone https://github.com/dai1504/K5-L2-DAY23-N53-CabinDataQC.git` rồi `cd K5-L2-DAY23-N53-CabinDataQC`). Kéo `main`, đọc `report/team/2A202603202_NguyễnThanhThản.md`, I-018–I-023 và các bảng hồ sơ. Chỉnh báo cáo theo việc mình thực sự làm, rồi:

```sh
git config --local user.name "Nguyễn Thanh Thản"
git config --local user.email "EMAIL_GITHUB_CUA_THAN"
git pull --ff-only origin main
nano "report/team/2A202603202_NguyễnThanhThản.md"
git diff -- "report/team/2A202603202_NguyễnThanhThản.md"
git add "report/team/2A202603202_NguyễnThanhThản.md"
git commit -m "Confirm consent and split individual report"
git push origin main
```

## 4. Đào Quang Tuấn · 2A202603194 · xác nhận phần OMS

Sau khi commit của Thản đã lên fork, dùng bản clone riêng (nếu chưa có: `git clone https://github.com/dai1504/K5-L2-DAY23-N53-CabinDataQC.git` rồi `cd K5-L2-DAY23-N53-CabinDataQC`). Kéo `main`, đọc `report/team/2A202603194_ĐàoQuangTuấn.md`, I-001–I-011 và ảnh OMS. Chỉnh báo cáo theo việc mình thực sự làm, rồi:

```sh
git config --local user.name "Đào Quang Tuấn"
git config --local user.email "EMAIL_GITHUB_CUA_TUAN"
git pull --ff-only origin main
nano "report/team/2A202603194_ĐàoQuangTuấn.md"
git diff -- "report/team/2A202603194_ĐàoQuangTuấn.md"
git add "report/team/2A202603194_ĐàoQuangTuấn.md"
git commit -m "Confirm OMS individual report"
git push origin main
```

## Kiểm cuối và nộp riêng

Sau commit cuối, Nguyễn Đại kéo `main` và chạy:

```sh
git pull --ff-only origin main
python3 src/kiem_cabin.py lo/CAB-B01 --out /tmp/report_CAB-B01_kiem_lai.csv
cmp /tmp/report_CAB-B01_kiem_lai.csv ket-qua/report_CAB-B01.csv
python3 -m unittest discover -s tests -q
git status --short
git log -4 --format='%h %an: %s'
```

`cmp` không in gì nghĩa là report tái tạo trùng report nộp. Lệnh `git log` phải hiện commit của bốn tài khoản nếu mỗi người đã xác nhận bằng commit riêng. Ô 5 trong `local/tu_cham_<MSSV>.csv` bị Git bỏ qua, mỗi người tự điền và tải lên LMS bằng tài khoản cá nhân. Mỗi người cũng tự nộp URL fork public trên LMS. Không đưa Ô 5 vào commit.
