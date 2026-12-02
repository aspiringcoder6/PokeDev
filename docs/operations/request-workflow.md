# Luồng hồ sơ yêu cầu qua Lark

Backend PokeDev nhận hồ sơ và điều phối toàn bộ tiến trình. Một `chat_id` có một hồ sơ. Kiro CLI chạy từng bước với [prompt Markdown](../../adlc-flow/langflow/adlc/request_prompts/README.md). Agent dùng quyền Git do người vận hành cấp qua cấu hình Kiro, bao gồm khả năng kiểm tra và merge đúng revision của PR.

Đặt `POKEDEV_REQUEST_CONNECTOR_TOKEN` cho API nội bộ, `POKEDEV_REQUEST_KIRO_AGENT` thành tên agent đã cấu hình trong Kiro, và tùy chọn `POKEDEV_REQUEST_DATA_DIR` để chọn nơi lưu SQLite, workspace và tài liệu HTML. Nên đặt thư mục dữ liệu trên đĩa bền vững.

## Chạy local và deploy

Bước 6.5 dùng cùng profile `POKEDEV_REQUEST_KIRO_AGENT` trong một phiên ACP mới và workspace review riêng. Backend chỉ gửi hồ sơ, spec, task, kế hoạch task và revision cần review. Để phiên review không nhận ký ức lưu ngoài phiên, chạy Kiro của dịch vụ với Memory ở chế độ `off` trong `/memories → config`. [Cài đặt Memory của Kiro CLI](https://kiro.dev/changelog/cli/2-29/)

- **Local** dùng phiên đăng nhập từ `kiro-cli login` của tài khoản Windows chạy backend. Để `KIRO_HOME` mặc định. Có thể lưu cấu hình local và PEM trong `config/local/`, thư mục đã được Git ignore. Từ thư mục gốc của PokeDev, chạy:

  ```powershell
  Set-Location adlc-flow
  .\.venv\Scripts\python.exe -m langflow run --backend-only --env-file ../config/local/pokedev.env
  ```

- **Deploy** dùng phiên riêng của tài khoản chạy backend. Có thể đặt `KIRO_HOME` thành đường dẫn tuyệt đối tới thư mục Kiro bền vững của dịch vụ. Dùng cùng tài khoản và môi trường đó để chạy `kiro-cli login --use-device-flow`, xác nhận mã trên trình duyệt, rồi kiểm tra bằng `kiro-cli whoami`. Đặt profile dưới `agents/` trong thư mục Kiro của dịch vụ. [Xác thực Kiro CLI](https://kiro.dev/docs/getting-started/authentication/#remote-machine-authentication-cli)

Backend truyền các biến môi trường `POKEDEV_REQUEST_GITHUB_REPOSITORY`, `GITHUB_APP_ID`, `GITHUB_APP_CLIENT_ID` và `GITHUB_APP_PRIVATE_KEY_PATH` cho tiến trình Kiro. Profile của agent dùng đường dẫn PEM và các ID này để tự lấy installation token cho repo đã cấu hình. Giữ PEM ngoài các file Git theo dõi, workspace clone và hồ sơ chat.

Khi triển khai, agent commit và push nhánh candidate lên GitHub, tạo hoặc cập nhật đúng PR, rồi đọc lại SHA từ GitHub để chuyển review. Khi test trực tiếp không có Lark, dùng sự kiện `approval` hoặc `rejection` với đúng người tạo và `gate_id` của lượt test nếu workflow đang chờ duyệt. Giữ thao tác ghi GitHub của lượt test trên các nhánh demo.

## API cho connector Lark

Các endpoint dưới đây dùng prefix `/api/v1/pokedev/requests`. Connector gửi bearer token ở header `Authorization` cho API trạng thái, sự kiện và outbox.

| Method | Path | Vai trò |
| --- | --- | --- |
| POST | `/events` | Nhận hồ sơ hoặc phản hồi gate, trả 202 khi tiếp nhận |
| GET | `/chats/{chat_id}` | Đọc trạng thái hiện tại, gate đang chờ và link tài liệu |
| GET | `/chats/{chat_id}/outbox?after=0` | Đọc tối đa 100 sự kiện sau số thứ tự đã gửi |
| GET | `/docs/{doc_id}` | Mở HTML qua link ngẫu nhiên. Ai có link đều xem được |

Ví dụ hồ sơ mới:

```json
{
  "event_id": "lark-message-id",
  "chat_id": "lark-chat-id",
  "sender_id": "lark-user-id",
  "kind": "request",
  "request": {
    "title": "Tên hồ sơ",
    "requirement": "Mô tả yêu cầu",
    "repository": "organization/repository",
    "base_branch": "main",
    "references": ["Đường dẫn tài liệu liên quan"]
  }
}
```

Connector lấy ID chat, sự kiện và người gửi từ tin nhắn Lark đã xác thực. Một phản hồi gửi `event_id` mới, `chat_id` ban đầu, `sender_id` và `gate_id` từ sự kiện chờ. Đặt `kind: "clarification"` cùng `answer` ở bước 2.5, hoặc `kind: "approval"` / `"rejection"` ở bước 7. Bản đầu dùng người tạo hồ sơ để trả lời cả hai gate. Gate duyệt gắn với số PR và SHA đã review.

Connector đọc outbox, gửi `message`, câu hỏi hoặc thông tin PR của gate, và ghép `document.path` với địa chỉ backend mà người dùng Lark truy cập được. Lưu `seq` sau khi gửi thành công và dùng nó ở lần đọc tiếp theo.

## HTML và vận hành

Sau mỗi lần triển khai task, reviewer kiểm tra đúng SHA của PR trong workspace riêng. Nếu chưa đạt, backend chuyển nhận xét về agent triển khai để sửa trên cùng PR, tối đa ba vòng triển khai và review cho mỗi task. Nếu lượt thứ ba vẫn chưa đạt, backend lưu trạng thái `blocked` và ghi kết quả vào outbox. Chỉ khi mọi task đạt, luồng mới chuyển sang đánh giá merge ở bước 7.

Spec, kế hoạch tổng, phân rã task, kế hoạch từng task và đánh giá trước merge dùng cùng template HTML. Đầu vào tài liệu là text với heading Markdown, đoạn văn và danh sách. Backend escape toàn bộ nội dung động và lưu file HTML dưới thư mục `docs/` trong thư mục dữ liệu của luồng.

Bước 3 gửi kế hoạch tổng và sơ đồ trình tự. Bước 4 gửi tài liệu phân rã với sơ đồ phụ thuộc và danh sách task theo thứ tự triển khai. Bước 5 gửi một tài liệu cho từng task, có sơ đồ từ khâu chuẩn bị đến kiểm tra. Mỗi tài liệu có link riêng trong outbox.

Khi tài liệu cần minh họa quy trình, nhánh quyết định hoặc thứ tự phụ thuộc, agent có thể thêm khối Markdown `flow`. Mỗi dòng là một đường đi, các bước nối bằng `->`. Backend dựng sơ đồ bằng CSS và JavaScript đóng gói cùng file HTML. Chọn một bước sẽ làm nổi bật các nhánh có bước đó. Nhãn do agent trả về được escape và chính sách bảo mật chỉ cho chạy script do backend tạo.

Gate và sự kiện được lưu trong SQLite. Tác vụ chạy nền trong tiến trình API. Nếu tiến trình chết giữa lúc agent đang thao tác Git, workflow không tự chạy lại. Kiểm tra PR và revision thực tế trước khi xử lý lượt bị gián đoạn.
