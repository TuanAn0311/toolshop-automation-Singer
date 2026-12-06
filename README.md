# toolshop-automation-Singer

[![CI](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/workflows/ci.yml)

Khung kiểm thử tự động Toolshop của nhóm **Singer** (UI, API, Network mocking, BDD và CI đa trình duyệt đối chiếu PROD vs BUGGY).

- **Hệ thống đích:** Toolshop [PROD](https://practicesoftwaretesting.com) và [BUGGY](https://with-bugs.practicesoftwaretesting.com)
- **Báo cáo lỗi Sprint 3:** [docs/BUG_REPORT.md](docs/BUG_REPORT.md) (7 lỗi thật phát hiện trên BUGGY, kèm ảnh chụp và trace trong artifact `report-buggy`)

---

## Phân công công việc

| Thành viên | Vai trò / Nhiệm vụ chính | Nhánh / PR |
| --- | --- | --- |
| **Nguyễn Mạnh Cường** (`ManhCuong2005`) | Dựng khung repo Sprint 1, viết 4 smoke test UI (`tests/ui/test_smoke.py`), chuẩn hóa Page Object Model, review và merge PR các sprint | `feature/ManhCuong-sprint1` (PR #1), review PR #2 & #3 |
| **Tuấn An** (`TuanAn0311`) | Hoàn thiện Page Object và bộ kiểm thử Sprint 2 (`tests/api/`, `tests/ui/test_sprint2.py`, `tests/ui/test_network.py`), BDD (`tests/bdd/`), thiết lập Docker Toolshop và CI 3 trình duyệt + Trace Viewer | `feature/sprint2` (PR #2), `feature/TuanAn-sprint2b` (PR #3) |
| **Trương Công Tiến Đạt** (`Truong Cong Tien Dat`) | Bổ sung job `buggy` trong `.github/workflows/ci.yml`, thực hành quy trình AI 2 commit (`tests/ui/test_ai_contact.py`), chạy đối chiếu toàn bộ bộ test trên BUGGY, phân loại kết quả, lập `docs/BUG_REPORT.md` và hoàn thiện `README.md` | `feature/sprint3` |

---

## Cài đặt

Yêu cầu **Python 3.12** và **Git**. Chạy trong thư mục gốc của repo:

### Windows (PowerShell)

```powershell
Copy-Item .env.example .env
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

### macOS / Linux

```bash
cp .env.example .env
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

`.env` chứa `BASE_URL`, `API_URL`, `ROUTE_PREFIX` (và tùy chọn `GITHUB_TOKEN` để tăng giới hạn GitHub API từ 60 lên 5000 req/giờ) và đã được `.gitignore` loại trừ. Nếu thiếu `BASE_URL`, pytest sẽ báo `BASE_URL is not set. Copy .env.example to .env`.

---

## Cách chạy kiểm thử

### 1. Chạy trên PROD (mặc định từ `.env`)

```powershell
# Windows PowerShell (dùng trực tiếp Python trong .venv)
.\.venv\Scripts\python.exe -m pytest                         # Toàn bộ bộ test (59 test)
.\.venv\Scripts\python.exe -m pytest -m smoke                # Chỉ smoke test
.\.venv\Scripts\python.exe -m pytest -m smoke --headed --slowmo 300
.\.venv\Scripts\python.exe -m pytest tests/api tests/ui -q   # API + UI
.\.venv\Scripts\python.exe -m pytest tests/bdd -v            # BDD
```

```bash
# macOS / Linux (sau khi source .venv/bin/activate)
pytest
pytest -m smoke
pytest -n 2
```

### 2. Chạy trên BUGGY (site công khai)

BUGGY dùng hash routing (`/#/auth/login`), nên cần truyền `ROUTE_PREFIX=/#`:

```powershell
# Windows PowerShell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
.\.venv\Scripts\python.exe -m pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

```bash
# macOS / Linux
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com \
ROUTE_PREFIX=/# \
pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Mở terminal mới (hoặc xóa 3 biến môi trường) để quay lại chạy trên PROD.

---

## Bảng Test Case

Bộ kiểm thử chính gồm các ca UI (`tests/ui/`), API (`tests/api/`) và BDD (`tests/bdd/`), kèm các bài tham chiếu buổi 1–2 (`tests/buoi1/`, `tests/buoi2/`).

| ID | Chức năng | Mô tả | Các bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| `TC-UI-01` | Tìm kiếm UI (`smoke`) | Tìm `pliers` trên trang chủ | Mở trang chủ → nhập `pliers` → bấm Search | `pliers` | Có kết quả; caption chứa `pliers`; mọi tên sản phẩm đều chứa `pliers` |
| `TC-UI-02` | Giỏ hàng (`smoke`) | Thêm 3 `Claw Hammer` vào giỏ | Mở `Claw Hammer` → nhập số lượng `3` → bấm Add to cart | `Claw Hammer`, `qty=3` | Hiện toast `"Product added to shopping cart"`, badge giỏ hàng hiển thị `3` |
| `TC-UI-03` | Đăng nhập (`smoke`) | Đăng nhập sai email | Mở `/auth/login` → nhập email ngẫu nhiên → bấm Login | Email `uuid@example.com` | Hiện `"Invalid email or password"`, URL kết thúc bằng `/auth/login` |
| `TC-UI-04` | Liên hệ (`smoke`) | Gửi form Contact trống | Mở `/contact` → bấm Send khi để trống form | *(trống)* | Hiển thị `"Subject is required"` và `"Message is required"` |
| `TC-UI-05` | Sắp xếp sản phẩm | Sắp xếp theo giá tăng/giảm | Mở trang chủ → chọn sort `price,asc` / `price,desc` | `price,asc`, `price,desc` | Danh sách giá trên trang đầu đúng thứ tự đã chọn |
| `TC-UI-06` | Lọc danh mục | Lọc theo danh mục `Hammer` | Mở trang chủ → tích checkbox `Hammer` | `Hammer` | Mọi tên sản phẩm hiển thị đều chứa `hammer` |
| `TC-UI-07` | Chi tiết sản phẩm | Xem chi tiết `Claw Hammer` | Mở trang chủ → mở sản phẩm `Claw Hammer` | `Claw Hammer` | Tiêu đề là `"Claw Hammer"` và đơn giá `> 0` |
| `TC-UI-08` | Đăng nhập | Gửi form đăng nhập trống | Mở `/auth/login` → bấm Login khi trống | *(trống)* | Hiện `"Email is required"` và `"Password is required"` |
| `TC-UI-09` | Tài khoản | Dùng lại `storage_state` đã đăng nhập | Tạo user qua fixture → mở `/account` bằng `logged_in_page` | `test_user` | Tiêu đề `"My account"`, menu người dùng chứa `"QA Bot"` |
| `TC-UI-10` | Giỏ hàng | Quay lại mua sắm từ giỏ hàng | Thêm `Claw Hammer` → vào giỏ → bấm Continue Shopping | `Claw Hammer` | Điều hướng về lưới sản phẩm trang chủ |
| `TC-UI-11` | Network mocking (`smoke`) | Chặn tải ảnh trên trang chủ | Chặn URL ảnh (`route.abort()`) → mở trang chủ | Regex ảnh | Vẫn hiển thị danh sách sản phẩm và ghi nhận có request ảnh bị chặn |
| `TC-UI-12` | Network mocking (`smoke`) | Giả lập API trả danh sách rỗng | Mock `/products` trả JSON rỗng → mở trang chủ | `EMPTY_PAGE` | Hiện `"There are no products found."` và 0 thẻ sản phẩm |
| `TC-UI-13` | Liên hệ (AI reviewed) | Gửi form Contact thiếu Subject | Mở `/contact` → điền các ô trừ Subject → bấm Send | `An Nguyen`, `an.nguyen@example.com` | `subject-error` hiển thị đúng `"Subject is required"` |
| `TC-API-01` | Sản phẩm API | Kiểm tra contract phân trang `GET /products` | Gọi `GET /products` | *(none)* | HTTP 200; đủ `current_page`, `data`, `per_page`, `total`, `last_page`; `id`, `name`, `price > 0` hợp lệ |
| `TC-API-02` | Tìm kiếm API | Data-driven tìm theo từ khóa | Đọc `data/search_keywords.json` → gọi `GET /products/search?q=...` | `pliers`, `hammer`, `saw`, `wrench` | HTTP 200; có kết quả và mọi tên trả về đều chứa từ khóa |
| `TC-API-03` | Bảo mật / 4xx API | Truy cập tài nguyên bảo vệ hoặc không tồn tại | Gọi `GET /users/me` (không token) và `GET /products/does-not-exist` | `/users/me`, `/products/does-not-exist` | Trả về lần lượt HTTP `401` và `404` |
| `TC-API-04` | Đăng ký API | Validate body rỗng | Gửi `POST /users/register` với `{}` | `{}` | HTTP `422` kèm lỗi trường `email` và `password` |
| `TC-API-05` | Hồ sơ API | Xác thực bằng Bearer token | Gọi `GET /users/me` với `auth_headers` | `test_user`, `auth_token` | HTTP `200`, `email` khớp `test_user` |
| `TC-API-06` | Health API | Kiểm tra trạng thái hệ thống | Gọi `GET /status` | *(none)* | HTTP `200` và `app_name == "Toolshop"` |
| `TC-API-07` | Giỏ hàng API | Tạo giỏ và thêm sản phẩm | `POST /carts` → `POST /carts/{id}` (`qty=2`) → `GET /carts/{id}` | `qty=2` | Lưu đúng sản phẩm với `quantity == 2` |
| `TC-BDD-01` | Giỏ hàng BDD | Tính tiền dòng và tổng giỏ hàng | Mở trang chủ → tìm và chọn sản phẩm → thêm `qty` → vào giỏ | `Combination Pliers` (`1`), `Claw Hammer` (`3`) | Tên và số lượng khớp; `line_price == unit_price × qty`; `cart_total == sum(line_prices)` |

*(Ghi chú: Thư mục `tests/buoi1/` và `tests/buoi2/` chứa thêm các bài thực hành POM, API bảo mật đăng ký `test_b2_4c`, route patch giá và GitHub REST API.)*

---

## Quy tắc mã nguồn

- Locator và thao tác nằm trong `pages/`; assertion nằm trong `tests/`.
- Không dùng `time.sleep()` hay `wait_for_timeout()`.
- Mỗi test có marker (`smoke`, `regression`, `ui`, `api`, `bdd`) và docstring 3 dòng (mục tiêu, điều kiện, kết quả mong đợi).
- Không dùng tài khoản dùng chung; test đăng nhập tạo tài khoản riêng qua API hoặc dùng email ngẫu nhiên `@example.com`.

Kiểm tra nhanh quy tắc:

```powershell
Select-String -Path tests\ui\*.py -Pattern "get_by_|locator\("
Select-String -Path pages\*.py -Pattern "expect\(|assert "
Select-String -Path tests\ui\*.py,pages\*.py -Pattern "sleep|wait_for_timeout"
```

```bash
grep -rnE "get_by_|locator\(" tests/ui/
grep -rnE "expect\(|assert " pages/
grep -rnE "sleep|wait_for_timeout" tests/ui/ pages/
```

---

## Sử dụng AI

Nhóm áp dụng quy trình **"AI viết nháp, người kiểm chứng"**: lưu nguyên vẹn bản do AI sinh ra ở commit đầu tiên để làm bằng chứng đối chiếu, sau đó soát theo quy tắc Page Object Model, định tuyến `ROUTE_PREFIX` và độ chặt của assertion rồi sửa ở commit thứ hai.

| Test | Công cụ | AI viết gì | Sai ở đâu | Em sửa thành | Commit |
| --- | --- | --- | --- | --- | --- |
| `test_contact_without_subject_shows_error` (`tests/ui/test_ai_contact.py`) | Antigravity AI | Gọi trực tiếp `page.goto("/contact")`, dùng `page.locator("[data-test=...]")` trong file test và kiểm `expect(...).to_be_visible()` | 1) Bỏ qua `ContactPage.open()` nên thiếu `ROUTE_PREFIX` khi chạy BUGGY; 2) Đặt locator thô trong `tests/ui/` vi phạm luật tách POM; 3) Assertion lỏng chỉ kiểm hiển thị mà không kiểm đúng chuỗi `"Subject is required"`; 4) Thiếu marker và docstring 3 dòng | Bổ sung `subject_error` và tham số `subject` tùy chọn vào `ContactPage` (`pages/contact_page.py`), dùng `ContactPage(page).open().fill_form(...).submit()`, siết assertion thành `expect(contact.subject_error).to_have_text("Subject is required")`, thêm `@pytest.mark.ui`, `@pytest.mark.regression` và docstring 3 dòng | Nháp: `68ac430`<br>Sửa: `26de09b` |
| API danh mục, đăng ký và đăng nhập | Codex | Bổ sung ca API và gom vào bộ test đồ án | Chưa kiểm kiểu dữ liệu các trường phân trang. Assertion đọc trực tiếp JSON phản hồi đăng nhập | Kiểm kiểu phân trang, liệt kê kết quả tìm kiếm lệch từ khóa và kiểm trường nhạy cảm mà không in giá trị | Nháp: `ed61d58`<br>Soát: `dde9e74` |
| Route HTTP 500 và BDD giỏ hàng | Codex | Bổ sung ca API lỗi vào bộ UI và tách bước tìm kiếm khỏi bước chọn sản phẩm | Ca route trùng với bài thực hành. Tên test BDD sinh tự động không theo mẫu Goal/Precondition/Expected | Giữ một ca route, khai báo test BDD và docstring rõ ràng, dùng lại LoginPage cho fixture lưu trạng thái | Nháp: `ed61d58`<br>Soát: `dde9e74` |

---

## Báo cáo lỗi trên BUGGY

Xem chi tiết tại [docs/BUG_REPORT.md](docs/BUG_REPORT.md).

- Đã xác nhận **7 lỗi thật** (xanh trên PROD, đỏ trên BUGGY, sai nghiệp vụ, kèm ảnh bằng chứng `docs/screenshots/BUG-001.png` – `BUG-005.png` và trace trong artifact `report-buggy`).
- Các test đỏ do khác biệt môi trường giữa PROD và `sprint5-with-bugs` (không có API `/carts`, token lưu ở `sessionStorage`, thiếu nút `continue-shopping`) được phân loại tách riêng ở mục **Không tính** cuối `docs/BUG_REPORT.md`.

---

## Kết quả CI và Trace Viewer

Workflow `.github/workflows/ci.yml` gồm 2 job ngang hàng:

- **`test` (`chromium`, `firefox`, `webkit`):** chạy toàn bộ bộ test trên Toolshop PROD tự dựng bằng Docker và tải lên artifact `report-<browser>` trong 7 ngày.
- **`buggy` (`chromium`, `continue-on-error: true`, `SPRINT: sprint5-with-bugs`, `ROUTE_PREFIX: /#`):** chạy nguyên bộ test trên Toolshop BUGGY tự dựng (không dùng `--reruns`) để thu thập `report-buggy.html` và `test-results/` vào artifact `report-buggy`. Job này **không** đưa vào status check bắt buộc của `main`.

[![CI xanh trên Chromium, Firefox và WebKit](docs/screenshots/ci-green.png)](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/runs/45388659896)

![Trace Viewer hiển thị bước chờ phản hồi thất bại và ảnh trang Toolshop](docs/screenshots/trace-viewer.png)

Với test lỗi trên CI, tải artifact `report-<browser>` hoặc `report-buggy` từ lượt chạy Actions, giải nén và mở `trace.zip` bằng `playwright show-trace`.
