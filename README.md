# toolshop-automation-Singer

[![CI](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/workflows/ci.yml)

Khung kiểm thử tự động Toolshop của nhóm **Singer** (UI, API, Network mocking, BDD và CI đa trình duyệt đối chiếu PROD vs BUGGY).

- **Hệ thống đích:** Toolshop [PROD](https://practicesoftwaretesting.com) và [BUGGY](https://with-bugs.practicesoftwaretesting.com)
- **Báo cáo lỗi BUGGY:** [docs/BUG_REPORT.md](docs/BUG_REPORT.md) (10 lỗi thật độc lập phát hiện từ bộ test cuối trên artifact `report-buggy` của lượt CI `47634886698`, kèm ảnh bằng chứng `docs/screenshots/BUG-001.png` – `BUG-010.png` và trace)

---

## Phân công công việc

| Thành viên | Tài khoản GitHub | Vai trò / Nhiệm vụ chính | Nhánh / PR |
| --- | --- | --- | --- |
| **Nguyễn Mạnh Cường** | `ManhCuong2005` | Dựng khung repo Sprint 1, viết 4 smoke test UI (`tests/ui/test_smoke.py`), hoàn thiện Phần A (`pages/home_page.py`, `pages/contact_page.py`, bộ lọc thanh trượt, phân trang Next, nhãn điều hướng, mở tab mới GitHub, upload tệp Contact), review PR #2, #3, #5 | `feature/ManhCuong-sprint1` (PR #1), `feature/ManhCuong-final-ui` (PR #6) |
| **Tuấn An** | `TuanAn0311` | Hoàn thiện Page Object và bộ kiểm thử Sprint 2, BDD và CI 3 trình duyệt + Docker Toolshop; thực hiện Phần B (API đăng nhập/đăng ký/phân trang, tái sử dụng `LoginPage` trong `auth_state`, route HTTP 500, chuẩn hóa BDD `shopping.feature`), review & merge PR #6 | `feature/sprint2` (PR #2), `feature/TuanAn-sprint2b` (PR #3), `feature/TuanAn-hoan-thien` (PR #5) |
| **Trương Công Tiến Đạt** | `Truong-Cong-Tien-Dat` | Bổ sung job `buggy` trong `.github/workflows/ci.yml`, thực hành quy trình AI 2 commit (`tests/ui/test_ai_contact.py`); thực hiện Phần C (review PR #5 & workflow CI, phân tích `report-buggy` từ CI cuối, cập nhật `docs/BUG_REPORT.md` 10 lỗi + ảnh bằng chứng, hoàn thiện `README.md`, tạo `.github/PULL_REQUEST_TEMPLATE.md`) | `feature/sprint3` (PR #4), `feature/TienDat-final-docs` (PR C) |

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
python -m pip install -r requirements.txt
playwright install chromium
```

`.env` chứa `BASE_URL`, `API_URL`, `ROUTE_PREFIX` (và tùy chọn `GITHUB_TOKEN` để tăng giới hạn GitHub API từ 60 lên 5000 req/giờ) và đã được `.gitignore` loại trừ. Nếu thiếu `BASE_URL`, pytest sẽ báo `BASE_URL is not set. Copy .env.example to .env`.

---

## Cách chạy kiểm thử

### 1. Chạy trên PROD (mặc định từ `.env`)

```powershell
# Windows PowerShell (dùng trực tiếp Python trong .venv)
.\.venv\Scripts\python.exe -m pytest -n 4                   # Toàn bộ bộ test (65 test)
.\.venv\Scripts\python.exe -m pytest -m smoke               # Chỉ smoke test (9 test)
.\.venv\Scripts\python.exe -m pytest -m smoke --headed --slowmo 300
.\.venv\Scripts\python.exe -m pytest tests/api tests/ui -q  # API + UI
.\.venv\Scripts\python.exe -m pytest tests/bdd -v           # BDD
```

```bash
# macOS / Linux (sau khi source .venv/bin/activate)
python -m pytest -n 4
python -m pytest -m smoke
python -m pytest tests/api tests/ui -q
python -m pytest tests/bdd -v
```

### 2. Chạy trên BUGGY (site công khai)

BUGGY dùng hash routing (`/#/auth/login`), nên cần truyền `ROUTE_PREFIX=/#`:

```powershell
# Windows PowerShell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
.\.venv\Scripts\python.exe -m pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

```bash
# macOS / Linux
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com \
ROUTE_PREFIX=/# \
python -m pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Mở terminal mới (hoặc xóa 3 biến môi trường) để quay lại chạy trên PROD.

### Lý do chọn cấu hình chạy song song và rerun

| Môi trường | Cấu hình | Lý do |
| --- | --- | --- |
| Máy cá nhân | `python -m pytest -n 4` | Nhanh hơn rõ rệt so với chạy tuần tự mà không mở quá nhiều trình duyệt cùng lúc gây timeout trên site công khai. |
| CI, job `test` (PROD) | `-n 2 --reruns 1` | Runner GitHub có 2 vCPU; `--reruns 1` chỉ thử lại 1 lần để tránh nhiễu mạng tạm thời, đỏ cả 2 lần mới coi là lỗi. |
| CI, job `buggy` | `-n 2` (không rerun) | Chạy đối chiếu lỗi thật trên BUGGY; lỗi thật không mất đi khi chạy lại nên không dùng `--reruns`. |

---

## Bảng Test Case

Bộ kiểm thử chính gồm các ca UI (`tests/ui/`), API (`tests/api/`) và BDD (`tests/bdd/`) — tương ứng 29 test case (35 lượt chạy khi bung tham số), kèm 30 lượt chạy tham chiếu buổi 1–2 (`tests/buoi1/`, `tests/buoi2/`), tổng cộng **65 test** được thu thập.

| ID | Chức năng | Mô tả (`tên test`) | Các bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| `TC-UI-01` | Tìm kiếm UI (`smoke`) | Tìm `pliers` trên trang chủ (`test_search_pliers_shows_only_matching_products`) | Mở trang chủ → nhập `pliers` → bấm Search | `pliers` | Có kết quả; caption chứa `pliers`; mọi tên sản phẩm đều chứa `pliers` |
| `TC-UI-02` | Giỏ hàng (`smoke`) | Thêm 3 `Claw Hammer` vào giỏ (`test_add_three_claw_hammers_updates_cart_badge`) | Mở `Claw Hammer` → nhập số lượng `3` → bấm Add to cart | `Claw Hammer`, `qty=3` | Hiện toast `"Product added to shopping cart"`, badge giỏ hàng hiển thị `3` |
| `TC-UI-03` | Đăng nhập (`smoke`) | Đăng nhập sai email (`test_login_with_nonexistent_email_shows_error`) | Mở `/auth/login` → nhập email ngẫu nhiên → bấm Login | Email `uuid@example.com` | Hiện `"Invalid email or password"`, URL kết thúc bằng `/auth/login` |
| `TC-UI-04` | Liên hệ (`smoke`) | Gửi form Contact trống (`test_empty_contact_form_shows_required_errors`) | Mở `/contact` → bấm Send khi để trống form | *(trống)* | Hiển thị `"Subject is required"` và `"Message is required"` |
| `TC-UI-05` | Sắp xếp sản phẩm | Sắp xếp theo giá tăng/giảm (`test_product_list_sorts_by_price`) | Mở trang chủ → chọn sort `price,asc` / `price,desc` | `price,asc`, `price,desc` | Danh sách giá trên trang đầu đúng thứ tự đã chọn |
| `TC-UI-06` | Lọc danh mục | Lọc theo danh mục `Hammer` (`test_hammer_category_shows_only_hammer_products`) | Mở trang chủ → tích checkbox `Hammer` | `Hammer` | Mọi tên sản phẩm hiển thị đều chứa `hammer` |
| `TC-UI-07` | Bộ lọc thanh trượt | Hạ thanh trượt giá tối đa xuống 20 (`test_price_slider_max_twenty_limits_displayed_prices`) | Mở trang chủ → nhấn `PageDown` 4 lần trên `ngx-slider-max` | `aria-valuenow=20` | Tay cầm tối đa đọc `20`, lưới khớp phản hồi và mọi giá `<= 20` |
| `TC-UI-08` | Phân trang | Chuyển sang trang tiếp theo (`test_catalogue_next_page_shows_other_products`) | Mở trang chủ → lưu tên trang 1 → bấm nút Next | *(none)* | Danh sách sản phẩm trang sau không rỗng và khác trang đầu |
| `TC-UI-09` | Chi tiết sản phẩm | Xem chi tiết `Claw Hammer` (`test_product_detail_shows_selected_name_and_price`) | Mở trang chủ → mở sản phẩm `Claw Hammer` | `Claw Hammer` | Tiêu đề là `"Claw Hammer"` và đơn giá `> 0` |
| `TC-UI-10` | Đăng nhập | Gửi form đăng nhập trống (`test_empty_login_form_shows_required_field_errors`) | Mở `/auth/login` → bấm Login khi trống | *(trống)* | Hiện `"Email is required"` và `"Password is required"` |
| `TC-UI-11` | Tài khoản | Dùng lại `storage_state` đã đăng nhập (`test_account_page_reuses_saved_login_state`) | Tạo user qua fixture → mở `/account` bằng `logged_in_page` | `test_user` | Tiêu đề `"My account"`, menu người dùng chứa `"QA Bot"` |
| `TC-UI-12` | Giỏ hàng | Quay lại mua sắm từ giỏ hàng (`test_cart_continue_shopping_returns_to_product_list`) | Thêm `Claw Hammer` → chờ badge `1` → vào giỏ → bấm Continue Shopping | `Claw Hammer` | Giỏ chứa `Claw Hammer`, sau khi bấm quay về lưới sản phẩm trang chủ |
| `TC-UI-13` | Điều hướng UI | Kiểm tra chính tả nhãn trang chủ (`test_home_controls_show_contact_and_search_labels`) | Mở trang chủ → kiểm tra `nav_contact` và `search_button` | *(none)* | Liên kết hiển thị `"Contact"` và nút tìm kiếm hiển thị `"Search"` |
| `TC-UI-14` | Điều hướng tab mới | Mở repo GitHub từ footer (`test_footer_github_link_opens_repository_in_new_tab`) | Mở trang chủ → bấm link GitHub ở footer | `github.com/testsmith-io/practice-software-testing` | Tab mới mở repo Toolshop trên `github.com`; tab cũ giữ nguyên danh mục |
| `TC-UI-15` | Liên hệ (AI reviewed) | Gửi form Contact thiếu Subject (`test_contact_without_subject_shows_error`) | Mở `/contact` → điền các ô trừ Subject → bấm Send | `An Nguyen`, `an.nguyen@example.com` | `subject-error` hiển thị đúng `"Subject is required"` |
| `TC-UI-16` | Liên hệ (tải tệp lên) | Từ chối tệp đính kèm có nội dung (`test_contact_nonempty_attachment_shows_only_file_error`) | Mở `/contact` → điền hợp lệ (`Warranty`) → đính kèm `warranty.txt` có chữ → bấm Send | `warranty.txt` (`"Warranty question"`) | Chỉ hiện duy nhất lỗi `"File should be empty."` |
| `TC-UI-17` | Network mocking (`smoke`) | Chặn tải ảnh trên trang chủ (`test_home_shows_products_when_image_requests_are_blocked`) | Chặn URL ảnh (`route.abort()`) → mở trang chủ | Regex ảnh | Vẫn hiển thị danh sách sản phẩm và ghi nhận có request ảnh bị chặn |
| `TC-UI-18` | Network mocking (`smoke`) | Giả lập API trả danh sách rỗng (`test_home_empty_products_response_shows_empty_state`) | Mock `/products` trả JSON rỗng → mở trang chủ | `EMPTY_PAGE` | Hiện `"There are no products found."` và 0 thẻ sản phẩm |
| `TC-UI-19` | Network mocking | Giả lập API `/products` trả HTTP 500 (`test_home_when_product_api_fails_page_stays_usable`) | Mock `/products` trả `500` → mở trang chủ | `status=500` | Không có thẻ sản phẩm nào và ô tìm kiếm vẫn nhập được |
| `TC-API-01` | Health API (`smoke`) | Kiểm tra trạng thái hệ thống (`test_status_returns_toolshop`) | Gọi `GET /status` | *(none)* | HTTP `200` và `app_name == "Toolshop"` |
| `TC-API-02` | Sản phẩm API | Kiểm tra contract phân trang `GET /products` (`test_products_response_has_pagination_and_valid_product_shape`) | Gọi `GET /products` | *(none)* | HTTP 200; đủ `current_page`, `per_page`, `total`, `last_page` kiểu `int`; `data` hợp lệ |
| `TC-API-03` | Tìm kiếm API | Data-driven tìm theo từ khóa (`test_product_search_returns_only_matching_names`) | Đọc `data/search_keywords.json` → gọi `GET /products/search?q=...` | `pliers`, `hammer`, `saw`, `wrench` | HTTP 200; có kết quả và mọi tên trả về đều chứa từ khóa |
| `TC-API-04` | Bảo mật / 4xx API | Truy cập tài nguyên bảo vệ hoặc không tồn tại (`test_protected_or_missing_resource_returns_expected_4xx`) | Gọi `GET /users/me` (không token) và `GET /products/does-not-exist` | `/users/me`, `/products/does-not-exist` | Trả về lần lượt HTTP `401` và `404` |
| `TC-API-05` | Đăng ký API | Validate body rỗng (`test_register_empty_body_returns_422_field_errors`) | Gửi `POST /users/register` với `{}` | `{}` | HTTP `422` kèm lỗi trường `email` và `password` |
| `TC-API-06` | Bảo mật đăng ký API | Không lộ mật khẩu khi đăng ký (`test_register_response_does_not_expose_password`) | Gửi `POST /users/register` với email mới và mật khẩu mạnh | `new_email()`, `strong_password()` | HTTP `201` và JSON phản hồi không chứa khóa `password` |
| `TC-API-07` | Đăng nhập API | Đăng nhập cấp Bearer token (`test_login_with_own_account_returns_bearer_token`) | Gửi `POST /users/login` với `test_user` | `test_user` | HTTP `200`, `token_type == "bearer"` và `access_token` khác rỗng |
| `TC-API-08` | Hồ sơ API | Xác thực bằng Bearer token (`test_users_me_with_token_returns_own_profile`) | Gọi `GET /users/me` với `auth_headers` | `test_user`, `auth_token` | HTTP `200`, `email` khớp `test_user` |
| `TC-API-09` | Giỏ hàng API | Tạo giỏ và thêm sản phẩm (`test_cart_add_product_quantity_two_is_stored`) | `POST /carts` → `POST /carts/{id}` (`qty=2`) → `GET /carts/{id}` | `qty=2` | Lưu đúng sản phẩm với `quantity == 2` |
| `TC-BDD-01` | Giỏ hàng BDD | Tính tiền dòng và tổng giỏ hàng (`test_cart_add_selected_quantity_shows_correct_prices`) | Mở trang chủ → tìm và chọn sản phẩm → thêm `qty` → vào giỏ | `Combination Pliers` (`2`), `Claw Hammer` (`3`) | Tên và số lượng khớp; `line_price == unit_price × qty`; `cart_total == sum(line_prices)` |

*(Ghi chú: Thư mục `tests/buoi1/` và `tests/buoi2/` chứa thêm 30 bài thực hành tham chiếu POM, API bảo mật đăng ký `test_b2_4c`, route patch giá và GitHub REST API.)*

---

## Quy tắc mã nguồn

- Locator và thao tác nằm trong `pages/`; assertion nằm trong `tests/`.
- Không dùng `time.sleep()` hay `wait_for_timeout()`.
- Mỗi test có marker (`smoke`, `regression`, `ui`, `api`, `bdd`) và docstring 3 dòng (`Goal`, `Precondition`, `Expected`).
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

| Test / Nhóm test | Công cụ | AI viết gì | Sai ở đâu | Nhóm sửa thành | Commit |
| --- | --- | --- | --- | --- | --- |
| `test_contact_without_subject_shows_error` (`tests/ui/test_ai_contact.py`) | Antigravity AI | Gọi trực tiếp `page.goto("/contact")`, dùng `page.locator("[data-test=...]")` trong file test và kiểm `expect(...).to_be_visible()` | 1) Bỏ qua `ContactPage.open()` nên thiếu `ROUTE_PREFIX` khi chạy BUGGY; 2) Đặt locator thô trong `tests/ui/` vi phạm luật tách POM; 3) Assertion lỏng chỉ kiểm hiển thị mà không kiểm đúng chuỗi `"Subject is required"`; 4) Thiếu marker và docstring 3 dòng | Bổ sung `subject_error` và tham số `subject` tùy chọn vào `ContactPage` (`pages/contact_page.py`), dùng `ContactPage(page).open().fill_form(...).submit()`, siết assertion thành `expect(contact.subject_error).to_have_text("Subject is required")`, thêm `@pytest.mark.ui`, `@pytest.mark.regression` và docstring 3 dòng | Nháp: `68ac430`<br>Sửa: `26de09b` |
| API danh mục, đăng ký và đăng nhập | Codex | Bổ sung ca API và gom vào bộ test đồ án | Chưa kiểm kiểu dữ liệu các trường phân trang. Assertion đọc trực tiếp JSON phản hồi đăng nhập | Kiểm kiểu phân trang, liệt kê kết quả tìm kiếm lệch từ khóa và kiểm trường nhạy cảm mà không in giá trị | Nháp: `ed61d58`<br>Soát: `dde9e74` |
| Route HTTP 500 và BDD giỏ hàng | Codex | Bổ sung ca API lỗi vào bộ UI và tách bước tìm kiếm khỏi bước chọn sản phẩm | Ca route trùng với bài thực hành. Tên test BDD sinh tự động không theo mẫu Goal/Precondition/Expected | Giữ một ca route, khai báo test BDD và docstring rõ ràng, dùng lại LoginPage cho fixture lưu trạng thái | Nháp: `ed61d58`<br>Soát: `dde9e74` |
| Phần A: thanh trượt giá, phân trang Next, nhãn điều hướng, tab mới GitHub, upload Contact (`tests/ui/test_catalogue_navigation.py`, `tests/ui/test_ai_contact.py`) | Codex (`ManhCuong2005`) | Sinh 5 test UI mới cùng thao tác Page Object trong `pages/home_page.py` | Tay trượt chưa định vị theo tên `ngx-slider-max`, chưa lọc phản hồi `OPTIONS`, chưa đối chiếu đủ số giá & DOM với danh sách phản hồi; ca Continue Shopping chưa đồng bộ badge giỏ hàng trước khi vào giỏ | Định vị đúng `ngx-slider-max`, bỏ qua `OPTIONS` trong `is_product_list`, đối chiếu đầy đủ `product_names` và `product_prices`, so tập sản phẩm 2 trang, kiểm lỗi duy nhất ở upload Contact, kiểm hostname + path tab GitHub, đồng bộ badge giỏ hàng và chuẩn hóa docstring 4 smoke test | Nháp: `ee23202` (PR #6: `231fd65`)<br>Soát: `4d26122` (PR #6: `12b1cae`) |

---

## Báo cáo lỗi trên BUGGY

Xem chi tiết tại [docs/BUG_REPORT.md](docs/BUG_REPORT.md).

- Đã xác nhận **10 lỗi thật độc lập** (xanh 65/65 trên PROD, đỏ trên BUGGY, sai nghiệp vụ, kèm ảnh bằng chứng `docs/screenshots/BUG-001.png` – `BUG-010.png` và trace trong artifact `report-buggy` từ lượt CI `47634886698`).
- Các test đỏ do khác biệt môi trường giữa PROD và `sprint5-with-bugs` (không có API `/carts`, token lưu ở `sessionStorage`, thiếu nút `continue-shopping`) được phân loại tách riêng ở mục **Không tính** cuối `docs/BUG_REPORT.md`.

---

## Kết quả CI và Trace Viewer

Workflow `.github/workflows/ci.yml` gồm 2 job ngang hàng:

- **`test` (`chromium`, `firefox`, `webkit`):** chạy toàn bộ 65 test trên Toolshop PROD tự dựng bằng Docker (`-n 2 --reruns 1`) và tải lên artifact `report-<browser>` trong 7 ngày.
- **`buggy` (`chromium`, `continue-on-error: true`, `SPRINT: sprint5-with-bugs`, `ROUTE_PREFIX: /#`):** chạy nguyên bộ test trên Toolshop BUGGY tự dựng (`-n 2`, không dùng `--reruns`) để thu thập `report-buggy.html` và `test-results/` vào artifact `report-buggy`. Job này **không** đưa vào status check bắt buộc của `main`.

[![CI xanh trên Chromium, Firefox và WebKit](docs/screenshots/ci-green.png)](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/runs/47634886698)

![Trace Viewer hiển thị bước chờ phản hồi thất bại và ảnh trang Toolshop](docs/screenshots/trace-viewer.png)

Với test lỗi trên CI, tải artifact `report-<browser>` hoặc `report-buggy` từ lượt chạy Actions, giải nén và mở `trace.zip` bằng `playwright show-trace`.
