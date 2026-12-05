# BUG_REPORT - Toolshop BUGGY

Một lỗi chỉ được tính khi: **xanh trên PROD, đỏ trên BUGGY, sai so với nghiệp vụ và có bằng chứng** (ảnh chụp hoặc trace). Nhiều test đỏ do cùng một nguyên nhân chỉ tính là **1 lỗi**.

- **Môi trường kiểm thử:** `https://with-bugs.practicesoftwaretesting.com` (API: `https://api-with-bugs.practicesoftwaretesting.com`, `ROUTE_PREFIX=/#`)
- **Môi trường đối chiếu (xanh toàn bộ):** `https://practicesoftwaretesting.com`
- **Lệnh chạy tại máy:** `BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html`
- **Artifact CI:** `report-buggy` (job `buggy` trong `.github/workflows/ci.yml`)
- **Ngày ghi nhận:** 2026-12-01

| Mã lỗi | Chức năng | Tiêu đề | Mức độ | Phát hiện bởi |
| --- | --- | --- | --- | --- |
| BUG-001 | Product Detail / Cart | Thêm sản phẩm vào giỏ hiện toast lỗi `"Oeps, something went wrong."` | High | `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge` |
| BUG-002 | Shopping Cart / Checkout | Thành tiền từng dòng sản phẩm hiển thị `$00.00` thay vì `đơn giá × số lượng` | Critical | `tests/bdd/test_shopping_bdd.py::test_cart_add_selected_quantity_shows_correct_prices` |
| BUG-003 | Login | Gửi form đăng nhập trống hiện `"Invalid email or password"` thay vì lỗi bắt buộc từng trường | Medium | `tests/ui/test_sprint2.py::test_empty_login_form_shows_required_field_errors` |
| BUG-004 | Product Search / Empty State | Không hiển thị thông báo `"There are no products found."` (`data-test="no-results"`) khi không có sản phẩm | Medium | `tests/ui/test_network.py::test_home_empty_products_response_shows_empty_state` |
| BUG-005 | Product Search (API & UI) | Tìm kiếm từ khóa `"wrench"` trả về cả sản phẩm không liên quan | Medium | `tests/api/test_products_api.py::test_product_search_returns_only_matching_names[wrench]` |
| BUG-006 | User Registration (API) | API đăng ký chấp nhận mật khẩu rò rỉ `"Welcome01!"` (trả HTTP 201 thay vì 422) | High | `tests/buoi2/test_b2_api.py::test_b2_4c_register_leaked_password_is_rejected` |
| BUG-007 | User Registration (API) | API đăng ký trả về trường `password` (dạng hash) trong JSON phản hồi | Critical | `tests/api/test_users_api.py::test_register_response_does_not_expose_password` |

---

## BUG-001 - Thêm sản phẩm vào giỏ hiện toast lỗi `"Oeps, something went wrong."`

- **Chức năng:** Chi tiết sản phẩm / Giỏ hàng (Add to cart)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Tìm `Claw Hammer` và mở trang chi tiết sản phẩm `Claw Hammer`.
  3. Nhập số lượng `3` vào ô số lượng và bấm `Add to cart`.
- **Kết quả mong đợi:** Hiện toast xác nhận thành công `"Product added to shopping cart"` và badge giỏ hàng hiển thị `3`.
- **Kết quả thực tế:** Badge giỏ hàng cập nhật lên `3` nhưng toast cảnh báo màu đỏ (`ngb-toast.bg-danger`) hiển thị nội dung `"Oeps, something went wrong."`.
- **Test phát hiện:** `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge`
- **Bằng chứng:** [`docs/screenshots/BUG-001.png`](screenshots/BUG-001.png), trace `tests-ui-test-smoke-py-test-add-three-claw-hammers-updates-cart-badge-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm test `tests/buoi1/test_b1_pom.py::test_b1_3_product_add_quantity_three_updates_cart_badge` đỏ.

## BUG-002 - Thành tiền từng dòng trong giỏ hàng hiển thị `$00.00`

- **Chức năng:** Giỏ hàng / Thanh toán (`#/checkout`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Tìm `hammer` và mở sản phẩm `Claw Hammer` (đơn giá `$11.48`).
  3. Nhập số lượng `3`, bấm `Add to cart`, rồi bấm biểu tượng giỏ hàng để vào `#/checkout`.
- **Kết quả mong đợi:** Cột thành tiền dòng (`data-test="line-price"`) hiển thị `$34.44` (`3 × $11.48`), khớp với tổng giỏ hàng `$34.44`.
- **Kết quả thực tế:** Cột thành tiền dòng hiển thị `$00.00` (`0.0 != 34.44`), dù dòng `Total` bên dưới vẫn tính `$34.44`. (Tương tự với `Combination Pliers` số lượng `1`: dòng hiển thị `$00.00` thay vì `$14.15`.)
- **Test phát hiện:** `tests/bdd/test_shopping_bdd.py::test_cart_add_selected_quantity_shows_correct_prices[chromium-hammer-Claw Hammer-3]`
- **Bằng chứng:** [`docs/screenshots/BUG-002.png`](screenshots/BUG-002.png), trace Sprint 3 `tests-bdd-test-cart-py-test-the-cart-charges-for-the-selected-quantity-chromium-hammer-claw-hammer-3/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `test_cart_add_selected_quantity_shows_correct_prices[chromium-pliers-Combination Pliers-2]` và `tests/buoi1/test_b1_pom.py::test_b1_4_cart_line_price_equals_unit_price_times_quantity` đỏ.

## BUG-003 - Gửi form đăng nhập trống hiện `"Invalid email or password"` thay vì báo lỗi từng trường

- **Chức năng:** Đăng nhập (`#/auth/login`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/auth/login` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/auth/login`.
  2. Để trống cả hai ô `Your E-mail *` và `Your password *`.
  3. Bấm nút `Login`.
- **Kết quả mong đợi:** Hiển thị thông báo lỗi bắt buộc cho từng trường: `"Email is required"` (`data-test="email-error"`) và `"Password is required"` (`data-test="password-error"`).
- **Kết quả thực tế:** Không hiển thị `email-error` hay `password-error`; thay vào đó form hiển thị thông báo chung `"Invalid email or password"`.
- **Test phát hiện:** `tests/ui/test_sprint2.py::test_empty_login_form_shows_required_field_errors`
- **Bằng chứng:** [`docs/screenshots/BUG-003.png`](screenshots/BUG-003.png), trace `tests-ui-test-sprint2-py-test-empty-login-form-shows-required-field-errors-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi1/test_b1_pom.py::test_b1_5_login_empty_form_shows_required_errors` đỏ.

## BUG-004 - Không hiển thị `"There are no products found."` khi kết quả rỗng

- **Chức năng:** Tìm kiếm sản phẩm / Trạng thái danh sách rỗng
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhập `zzz-no-such-tool` vào ô tìm kiếm rồi bấm nút tìm kiếm (`Serch`).
  3. Quan sát vùng hiển thị danh sách sản phẩm (hoặc giả lập phản hồi `/products` trả về mảng `data: []`).
- **Kết quả mong đợi:** Phần tử `data-test="no-results"` hiển thị đúng thông báo `"There are no products found."` và không có thẻ sản phẩm nào.
- **Kết quả thực tế:** Không có phần tử `data-test="no-results"` (`Actual value: None`). Khi tìm `zzz-no-such-tool` chỉ hiện đoạn chữ `"0 products found for 'zzz-no-such-tool'"`, còn khi `/products` trả danh sách rỗng thì vùng lưới hoàn toàn trống không có thông báo.
- **Test phát hiện:** `tests/buoi1/test_b1_pom.py::test_b1_2_search_unknown_keyword_shows_no_results_message` và `tests/ui/test_network.py::test_home_empty_products_response_shows_empty_state`
- **Bằng chứng:** [`docs/screenshots/BUG-004.png`](screenshots/BUG-004.png), trace `tests-buoi1-test-b1-pom-py-test-b1-2-search-unknown-keyword-shows-no-results-message-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi2/test_b2_network.py::test_b2_8_home_with_empty_product_list_shows_no_results` đỏ.

## BUG-005 - Tìm kiếm `"wrench"` trả về cả sản phẩm không chứa từ khóa

- **Chức năng:** Tìm kiếm sản phẩm (`GET /products/search?q=wrench` và giao diện Search)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` (API: `https://api-with-bugs.practicesoftwaretesting.com`, xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhập `wrench` vào ô Search và bấm nút tìm kiếm (`Serch`) — hoặc gọi `GET /products/search?q=wrench`.
  3. Kiểm tra danh sách tên sản phẩm trả về.
- **Kết quả mong đợi:** Chỉ trả về các sản phẩm có tên khớp từ khóa `wrench` (như `Adjustable Wrench`).
- **Kết quả thực tế:** Hệ thống trả về 4 sản phẩm: `Adjustable Wrench`, `Angled Spanner`, `Phillips Screwdriver` và `Circular Saw` — trong đó 3 sản phẩm không chứa `"wrench"`.
- **Test phát hiện:** `tests/api/test_products_api.py::test_product_search_returns_only_matching_names[wrench]`
- **Bằng chứng:** [`docs/screenshots/BUG-005.png`](screenshots/BUG-005.png), trace `tests-api-test-products-api-py-test-product-search-returns-only-matching-names-wrench/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi2/test_b2_api.py::test_b2_3_search_api_returns_only_matching_names[wrench]` đỏ.

## BUG-006 - API đăng ký chấp nhận mật khẩu đã rò rỉ (`Welcome01!`)

- **Chức năng:** Đăng ký tài khoản (`POST /users/register`)
- **Môi trường:** `https://api-with-bugs.practicesoftwaretesting.com` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Gửi `POST /users/register` với email hợp lệ chưa tồn tại và `"password": "Welcome01!"` (schema phẳng của BUGGY).
  2. Kiểm tra mã trạng thái HTTP trả về.
- **Kết quả mong đợi:** API từ chối mật khẩu yếu/rò rỉ với mã trạng thái `422`.
- **Kết quả thực tế:** API trả về `201 Created` và tạo tài khoản thành công với mật khẩu `"Welcome01!"`.
- **Test phát hiện:** `tests/buoi2/test_b2_api.py::test_b2_4c_register_leaked_password_is_rejected`
- **Bằng chứng:** Trace `tests-buoi2-test-b2-api-py-test-b2-4c-register-leaked-password-is-rejected/trace.zip` trong artifact `report-buggy`.

## BUG-007 - API đăng ký làm lộ trường `password` (hash) trong JSON phản hồi

- **Chức năng:** Đăng ký tài khoản (`POST /users/register`)
- **Môi trường:** `https://api-with-bugs.practicesoftwaretesting.com` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Gửi `POST /users/register` với thông tin đăng ký hợp lệ và mật khẩu mạnh.
  2. Kiểm tra các khóa (keys) trong JSON phản hồi HTTP `201`.
- **Kết quả mong đợi:** Phản hồi `201 Created` không chứa khóa `password`.
- **Kết quả thực tế:** JSON phản hồi chứa `"password": "<sha256-hash>"` (ví dụ: `"d9ba27707dee7c56910b4469fcfbc6c198e4d944c0981636babb73bc61c72009"`).
- **Test phát hiện:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`
- **Bằng chứng:** Trace Sprint 3 `tests-buoi2-test-b2-api-py-test-b2-5b-register-response-does-not-expose-password/trace.zip` trong artifact `report-buggy`.

---

## Không tính (Phân loại các test đỏ khác)

Các test dưới đây đỏ trên BUGGY nhưng **không tính là lỗi nghiệp vụ** theo bảng phân loại của môn học:

| Phân loại | Test đỏ / lỗi trên BUGGY | Giải thích |
| --- | --- | --- |
| **Khác môi trường** | `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored`<br>`tests/buoi2/test_b2_api.py::test_b2_6_cart_add_product_quantity_two_is_stored` | `POST /carts` trả `404 Resource not found` vì backend bản `sprint5-with-bugs` không cung cấp API `/carts` (giỏ hàng lưu phía client). |
| **Khác môi trường** | `tests/ui/test_sprint2.py::test_account_page_reuses_saved_login_state`<br>`tests/buoi2/test_b2_network.py::test_b2_11_account_page_with_token_injected_skips_login_form`<br>`tests/buoi2/test_b2_network.py::test_b2_12_logged_in_page_shows_user_menu` | BUGGY lưu token xác thực trong `sessionStorage` thay vì `localStorage`, nên `storage_state` và `localStorage.setItem('auth-token', ...)` không giữ phiên đăng nhập khi mở `#/account`. |
| **Khác môi trường** | `tests/ui/test_sprint2.py::test_cart_continue_shopping_returns_to_product_list`<br>`tests/buoi1/test_b1_pom.py::test_b1_6_cart_continue_shopping_returns_to_home` | Giao diện `#/checkout` của bản `sprint5-with-bugs` không có nút `data-test="continue-shopping"` (khác phiên bản UI giữa PROD và BUGGY). |
| **Khác dữ liệu** | *(Không có)* | Bộ test đã tránh hard-code số lượng sản phẩm (PROD 50, BUGGY 26) và id cố định theo quy ước trong `conftest.py`. |
| **Test sai, site chậm** | *(Không có)* | Tất cả 59 test đều chạy xanh trên PROD trước khi đối chiếu với BUGGY. |
