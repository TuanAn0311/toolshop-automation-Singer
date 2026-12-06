# BUG_REPORT - Toolshop BUGGY

Một lỗi chỉ được tính khi: **xanh trên PROD, đỏ trên BUGGY, sai so với nghiệp vụ và có bằng chứng** (ảnh chụp hoặc trace). Nhiều test đỏ do cùng một nguyên nhân chỉ tính là **1 lỗi**.

- **Môi trường kiểm thử:** `https://with-bugs.practicesoftwaretesting.com` (API: `https://api-with-bugs.practicesoftwaretesting.com`, `ROUTE_PREFIX=/#`) và bản Docker `sprint5-with-bugs` trên CI (`http://localhost:4200/#`, API `http://localhost:8091`)
- **Môi trường đối chiếu (xanh toàn bộ 65/65):** `https://practicesoftwaretesting.com` (và bản PROD Docker trên CI)
- **Lệnh chạy tại máy:** `BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html`
- **Artifact CI đối chiếu:** `report-buggy` từ lượt chạy [Actions #47634886698](https://github.com/TuanAn0311/toolshop-automation-Singer/actions/runs/47634886698) trên `main` (`4d26122`, sau khi merge PR #5 và PR #6): **41 passed, 22 failed, 2 errors** (gồm 10 lỗi thật độc lập và 7 test đỏ thuộc nhóm Không tính)
- **Ngày cập nhật:** 2026-12-06

| Mã lỗi | Chức năng | Tiêu đề | Mức độ | Phát hiện bởi |
| --- | --- | --- | --- | --- |
| BUG-001 | Product Detail / Cart | Thêm sản phẩm vào giỏ hiện toast lỗi `"Oeps, something went wrong."` | High | `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge` |
| BUG-002 | Shopping Cart / Checkout | Thành tiền từng dòng sản phẩm hiển thị `$00.00` thay vì `đơn giá × số lượng` | Critical | `tests/bdd/test_shopping_bdd.py::test_cart_add_selected_quantity_shows_correct_prices` |
| BUG-003 | Login | Gửi form đăng nhập trống hiện `"Invalid email or password"` thay vì lỗi bắt buộc từng trường | Medium | `tests/ui/test_sprint2.py::test_empty_login_form_shows_required_field_errors` |
| BUG-004 | Product Search / Empty State | Không hiển thị thông báo `"There are no products found."` (`data-test="no-results"`) khi không có sản phẩm | Medium | `tests/ui/test_network.py::test_home_empty_products_response_shows_empty_state` |
| BUG-005 | Product Search (API & UI) | Tìm kiếm từ khóa `"wrench"` trả về cả sản phẩm không liên quan | Medium | `tests/api/test_products_api.py::test_product_search_returns_only_matching_names[wrench]` |
| BUG-006 | User Registration (API) | API đăng ký chấp nhận mật khẩu rò rỉ `"Welcome01!"` (trả HTTP 201 thay vì 422) | High | `tests/buoi2/test_b2_api.py::test_b2_4c_register_leaked_password_is_rejected` |
| BUG-007 | User Registration (API) | API đăng ký trả về trường `password` (dạng hash) trong JSON phản hồi | Critical | `tests/api/test_users_api.py::test_register_response_does_not_expose_password` |
| BUG-008 | Navigation / Storefront UI | Nhãn menu điều hướng `Contact` bị sai chính tả thành `"Contakt"` | Low | `tests/ui/test_catalogue_navigation.py::test_home_controls_show_contact_and_search_labels` |
| BUG-009 | Price Filter / Slider | Hạ thanh trượt giá tối đa xuống `$20` vẫn hiển thị sản phẩm giá trên `$20` | High | `tests/ui/test_catalogue_navigation.py::test_price_slider_max_twenty_limits_displayed_prices` |
| BUG-010 | Contact Form / Attachment | Đã chọn `Subject = Warranty` nhưng khi gửi vẫn báo `"Subject is required"` và không kiểm lỗi tệp đính kèm | Medium | `tests/ui/test_ai_contact.py::test_contact_nonempty_attachment_shows_only_file_error` |

---

## BUG-001 - Thêm sản phẩm vào giỏ hiện toast lỗi `"Oeps, something went wrong."`

- **Chức năng:** Chi tiết sản phẩm / Giỏ hàng (Add to cart)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Tìm `Claw Hammer` và mở trang chi tiết sản phẩm `Claw Hammer`.
  3. Nhập số lượng `3` vào ô số lượng và bấm `Add to cart`.
- **Kết quả mong đợi:** Hiện toast xác nhận thành công `"Product added to shopping cart"` và badge giỏ hàng hiển thị `3`.
- **Kết quả thực tế:** Badge giỏ hàng cập nhật lên `3` nhưng toast cảnh báo màu đỏ (`ngb-toast.bg-danger`) hiển thị nội dung `"Oeps, something went wrong."`.
- **Test phát hiện:** `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge`
- **Bằng chứng:** [`docs/screenshots/BUG-001.png`](screenshots/BUG-001.png), trace `tests-ui-test-smoke-py-test-add-three-claw-hammers-updates-cart-badge-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi1/test_b1_pom.py::test_b1_3_product_add_quantity_three_updates_cart_badge` đỏ.

## BUG-002 - Thành tiền từng dòng trong giỏ hàng hiển thị `$00.00`

- **Chức năng:** Giỏ hàng / Thanh toán (`#/checkout`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Tìm `hammer` và mở sản phẩm `Claw Hammer` (đơn giá `$11.48`).
  3. Nhập số lượng `3`, bấm `Add to cart`, rồi bấm biểu tượng giỏ hàng để vào `#/checkout`.
- **Kết quả mong đợi:** Cột thành tiền dòng (`data-test="line-price"`) hiển thị `$34.44` (`3 × $11.48`), khớp với tổng giỏ hàng `$34.44`.
- **Kết quả thực tế:** Cột thành tiền dòng hiển thị `$00.00` (`[0.0] != [34.44 ± 0.001]`), dù dòng `Total` bên dưới vẫn tính `$34.44`. (Tương tự với `Combination Pliers` số lượng `2`, đơn giá `$14.15`: dòng hiển thị `$00.00` (`[0.0] != [28.3 ± 0.001]`) thay vì `$28.30`.)
- **Test phát hiện:** `tests/bdd/test_shopping_bdd.py::test_cart_add_selected_quantity_shows_correct_prices[chromium-hammer-Claw Hammer-3]`
- **Bằng chứng:** [`docs/screenshots/BUG-002.png`](screenshots/BUG-002.png), trace `tests-bdd-test-shopping-bdd-py-test-cart-add-selected-quantity-shows-correct-prices-chromium-hammer-claw-hammer-3/trace.zip` trong artifact `report-buggy` (trace Sprint 3 cũ: `tests-bdd-test-cart-py-test-the-cart-charges-for-the-selected-quantity-chromium-hammer-claw-hammer-3/trace.zip`).
- **Ghi chú:** Cùng nguyên nhân làm `test_cart_add_selected_quantity_shows_correct_prices[chromium-pliers-Combination Pliers-2]` và `tests/buoi1/test_b1_pom.py::test_b1_4_cart_line_price_equals_unit_price_times_quantity` đỏ.

## BUG-003 - Gửi form đăng nhập trống hiện `"Invalid email or password"` thay vì báo lỗi từng trường

- **Chức năng:** Đăng nhập (`#/auth/login`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/auth/login` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/auth/login`.
  2. Để trống cả hai ô `Your E-mail *` và `Your password *`.
  3. Bấm nút `Login`.
- **Kết quả mong đợi:** Hiển thị thông báo lỗi bắt buộc cho từng trường: `"Email is required"` (`data-test="email-error"`) và `"Password is required"` (`data-test="password-error"`).
- **Kết quả thực tế:** Không hiển thị `email-error` hay `password-error` (`Actual value: None`); thay vào đó form hiển thị thông báo chung `"Invalid email or password"`.
- **Test phát hiện:** `tests/ui/test_sprint2.py::test_empty_login_form_shows_required_field_errors`
- **Bằng chứng:** [`docs/screenshots/BUG-003.png`](screenshots/BUG-003.png), trace `tests-ui-test-sprint2-py-test-empty-login-form-shows-required-field-errors-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi1/test_b1_pom.py::test_b1_5_login_empty_form_shows_required_errors` đỏ.

## BUG-004 - Không hiển thị `"There are no products found."` khi kết quả rỗng

- **Chức năng:** Tìm kiếm sản phẩm / Trạng thái danh sách rỗng
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhập `zzz-no-such-tool` vào ô tìm kiếm rồi bấm nút tìm kiếm (`Serch`).
  3. Quan sát vùng hiển thị danh sách sản phẩm (hoặc giả lập phản hồi `/products` trả về mảng `data: []`).
- **Kết quả mong đợi:** Phần tử `data-test="no-results"` hiển thị đúng thông báo `"There are no products found."` và không có thẻ sản phẩm nào.
- **Kết quả thực tế:** Không có phần tử `data-test="no-results"` (`Actual value: None`). Khi tìm `zzz-no-such-tool` chỉ hiện đoạn chữ `"0 products found for 'zzz-no-such-tool'"`, còn khi `/products` trả danh sách rỗng thì vùng lưới hoàn toàn trống không có thông báo.
- **Test phát hiện:** `tests/ui/test_network.py::test_home_empty_products_response_shows_empty_state`
- **Bằng chứng:** [`docs/screenshots/BUG-004.png`](screenshots/BUG-004.png), trace `tests-ui-test-network-py-test-home-empty-products-response-shows-empty-state-chromium/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi1/test_b1_pom.py::test_b1_2_search_unknown_keyword_shows_no_results_message` và `tests/buoi2/test_b2_network.py::test_b2_8_home_with_empty_product_list_shows_no_results` đỏ.

## BUG-005 - Tìm kiếm `"wrench"` trả về cả sản phẩm không chứa từ khóa

- **Chức năng:** Tìm kiếm sản phẩm (`GET /products/search?q=wrench` và giao diện Search)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` (`API: https://api-with-bugs.practicesoftwaretesting.com`) và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhập `wrench` vào ô Search và bấm nút tìm kiếm (`Serch`) — hoặc gọi `GET /products/search?q=wrench`.
  3. Kiểm tra danh sách tên sản phẩm trả về.
- **Kết quả mong đợi:** Chỉ trả về các sản phẩm có tên khớp từ khóa `wrench` (như `Adjustable Wrench`).
- **Kết quả thực tế:** Hệ thống trả về 4 sản phẩm: `Adjustable Wrench`, `Angled Spanner`, `Phillips Screwdriver` và `Circular Saw` — trong đó 3 sản phẩm không chứa `"wrench"` (`Unexpected results for 'wrench': ['Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']`).
- **Test phát hiện:** `tests/api/test_products_api.py::test_product_search_returns_only_matching_names[wrench]`
- **Bằng chứng:** [`docs/screenshots/BUG-005.png`](screenshots/BUG-005.png), trace `tests-api-test-products-api-py-test-product-search-returns-only-matching-names-wrench/trace.zip` trong artifact `report-buggy`.
- **Ghi chú:** Cùng nguyên nhân làm `tests/buoi2/test_b2_api.py::test_b2_3_search_api_returns_only_matching_names[wrench]` đỏ.

## BUG-006 - API đăng ký chấp nhận mật khẩu đã rò rỉ (`Welcome01!`)

- **Chức năng:** Đăng ký tài khoản (`POST /users/register`)
- **Môi trường:** `https://api-with-bugs.practicesoftwaretesting.com` và CI Docker `sprint5-with-bugs` (`http://localhost:8091`, xanh trên PROD)
- **Các bước tái hiện:**
  1. Gửi `POST /users/register` với email hợp lệ chưa tồn tại và `"password": "Welcome01!"` (schema phẳng của BUGGY).
  2. Kiểm tra mã trạng thái HTTP trả về.
- **Kết quả mong đợi:** API từ chối mật khẩu yếu/rò rỉ với mã trạng thái `422`.
- **Kết quả thực tế:** API trả về `201 Created` (`assert 201 == 422`) và tạo tài khoản thành công với mật khẩu `"Welcome01!"`.
- **Test phát hiện:** `tests/buoi2/test_b2_api.py::test_b2_4c_register_leaked_password_is_rejected`
- **Bằng chứng:** [`docs/screenshots/BUG-006.png`](screenshots/BUG-006.png) (chụp phần assertion trong `report-buggy.html`), trace `tests-buoi2-test-b2-api-py-test-b2-4c-register-leaked-password-is-rejected/trace.zip` trong artifact `report-buggy`.

## BUG-007 - API đăng ký làm lộ trường `password` (hash) trong JSON phản hồi

- **Chức năng:** Đăng ký tài khoản (`POST /users/register`)
- **Môi trường:** `https://api-with-bugs.practicesoftwaretesting.com` và CI Docker `sprint5-with-bugs` (`http://localhost:8091`, xanh trên PROD)
- **Các bước tái hiện:**
  1. Gửi `POST /users/register` với thông tin đăng ký hợp lệ và mật khẩu mạnh.
  2. Kiểm tra các khóa (keys) trong JSON phản hồi HTTP `201`.
- **Kết quả mong đợi:** Phản hồi `201 Created` không chứa khóa `password`.
- **Kết quả thực tế:** Assertion thất bại với thông báo `"Registration response includes the password field"` (`assert not True`); JSON phản hồi chứa `"password": "<sha256-hash>"` (như ghi nhận trực tiếp trong phản hồi đăng ký ở BUG-006).
- **Test phát hiện:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`
- **Bằng chứng:** [`docs/screenshots/BUG-007.png`](screenshots/BUG-007.png) (chụp phần assertion trong `report-buggy.html`), trace `tests-api-test-users-api-py-test-register-response-does-not-expose-password/trace.zip` trong artifact `report-buggy` (trace Sprint 3 cũ: `tests-buoi2-test-b2-api-py-test-b2-5b-register-response-does-not-expose-password/trace.zip`).

## BUG-008 - Nhãn menu điều hướng `Contact` bị sai chính tả thành `"Contakt"`

- **Chức năng:** Điều hướng trang chủ / Header (`data-test="nav-contact"`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Kiểm tra nhãn của liên kết `Contact` trên thanh menu đầu trang và nút `Search`.
- **Kết quả mong đợi:** Liên kết điều hướng hiển thị đúng chữ `"Contact"` và nút tìm kiếm hiển thị `"Search"`.
- **Kết quả thực tế:** Phần tử `data-test="nav-contact"` hiển thị `"Contakt"` (`AssertionError: Locator expected to have text 'Contact' / Actual value: Contakt`). (Trên cùng trang cũng xuất hiện nhãn sai chính tả `"Sorth"` và `"Serch"`.)
- **Test phát hiện:** `tests/ui/test_catalogue_navigation.py::test_home_controls_show_contact_and_search_labels`
- **Bằng chứng:** [`docs/screenshots/BUG-008.png`](screenshots/BUG-008.png), trace `tests-ui-test-catalogue-navigation-py-test-home-controls-show-contact-and-search-labels-chromium/trace.zip` trong artifact `report-buggy`.

## BUG-009 - Thanh trượt giá tối đa `$20` không lọc sản phẩm có giá trên `$20`

- **Chức năng:** Bộ lọc khoảng giá (`ngx-slider-max`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhấn `PageDown` 4 lần trên tay cầm phải của thanh trượt giá (`ngx-slider-max`) để hạ mức tối đa từ `100` xuống `20` (`aria-valuenow="20"`).
  3. Kiểm tra giá các sản phẩm hiển thị trên lưới.
- **Kết quả mong đợi:** Mọi sản phẩm hiển thị trên lưới phải có đơn giá `<= 20`.
- **Kết quả thực tế:** Dù thanh trượt đã hiển thị `1 - 20` (`aria-valuenow="20"`), frontend gọi `GET /products?between=price,1&page=0` (thiếu giá trần `20`) nên lưới vẫn hiển thị sản phẩm vượt quá `$20`, ví dụ `[14.15, 12.01, 48.41, 14.24, 9.17, 13.41, ...]` (sản phẩm `Bolt Cutters` có giá `$48.41`).
- **Test phát hiện:** `tests/ui/test_catalogue_navigation.py::test_price_slider_max_twenty_limits_displayed_prices`
- **Bằng chứng:** [`docs/screenshots/BUG-009.png`](screenshots/BUG-009.png), trace `tests-ui-test-catalogue-navigation-py-test-price-slider-max-twenty-limits-displayed-prices-chromium/trace.zip` trong artifact `report-buggy`.

## BUG-010 - Form Contact báo `"Subject is required"` dù đã chọn `Subject = Warranty`

- **Chức năng:** Liên hệ / Tải tệp đính kèm (`#/contact`)
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com/#/contact` và CI Docker `sprint5-with-bugs` (xanh trên PROD)
- **Các bước tái hiện:**
  1. Mở `https://with-bugs.practicesoftwaretesting.com/#/contact`.
  2. Điền đầy đủ `First name`, `Last name`, `Email`, `Message` hợp lệ và chọn `Warranty` ở ô `Subject`.
  3. Đính kèm tệp `warranty.txt` có nội dung (`"Warranty question"`) và bấm `Send`.
- **Kết quả mong đợi:** Chỉ hiển thị đúng 1 lỗi đính kèm `"File should be empty."` (`data-test="attachment-error"`), giống hành vi trên PROD.
- **Kết quả thực tế:** Ô `Subject` đã chọn `"Warranty"` nhưng vẫn báo lỗi đỏ `"Subject is required"`, còn `data-test="attachment-error"` không xuất hiện (`Actual value: None`).
- **Test phát hiện:** `tests/ui/test_ai_contact.py::test_contact_nonempty_attachment_shows_only_file_error`
- **Bằng chứng:** [`docs/screenshots/BUG-010.png`](screenshots/BUG-010.png), trace `tests-ui-test-ai-contact-py-test-contact-nonempty-attachment-shows-only-file-error-chromium/trace.zip` trong artifact `report-buggy`.

---

## Không tính (Phân loại các test đỏ khác)

Các test dưới đây đỏ trên BUGGY trong artifact `report-buggy` nhưng **không tính là lỗi nghiệp vụ** theo bảng phân loại của môn học:

| Phân loại | Test đỏ / lỗi trên BUGGY | Giải thích |
| --- | --- | --- |
| **Khác môi trường** | `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored`<br>`tests/buoi2/test_b2_api.py::test_b2_6_cart_add_product_quantity_two_is_stored` | `POST /carts` trả `404 Resource not found` vì backend bản `sprint5-with-bugs` không cung cấp API `/carts` (giỏ hàng lưu phía client). |
| **Khác môi trường** | `tests/ui/test_sprint2.py::test_account_page_reuses_saved_login_state`<br>`tests/buoi2/test_b2_network.py::test_b2_11_account_page_with_token_injected_skips_login_form`<br>`tests/buoi2/test_b2_network.py::test_b2_12_logged_in_page_shows_user_menu` | BUGGY lưu token xác thực trong `sessionStorage` thay vì `localStorage`, nên `storage_state` và `localStorage.setItem('auth-token', ...)` không giữ phiên đăng nhập khi mở `#/account`. |
| **Khác phiên bản / Khác môi trường (Timeout)** | `tests/ui/test_sprint2.py::test_cart_continue_shopping_returns_to_product_list`<br>`tests/buoi1/test_b1_pom.py::test_b1_6_cart_continue_shopping_returns_to_home` | Giao diện `#/checkout` của bản `sprint5-with-bugs` không có nút `data-test="continue-shopping"`, dẫn đến `Locator.click: Timeout 30000ms exceeded`. |
| **Khác dữ liệu** | *(Không có)* | Bộ test đã tránh hard-code số lượng sản phẩm (PROD 50, BUGGY 26) và id cố định theo quy ước trong `conftest.py`. |
| **Test sai, site chậm** | *(Không có)* | Tất cả 65 test đều chạy xanh trên PROD ở cả 3 trình duyệt trên CI trước khi đối chiếu với BUGGY. |
