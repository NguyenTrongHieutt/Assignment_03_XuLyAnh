# Quy định viết báo cáo (Assignment_03.tex)

## 1. Ngắn gọn nhưng đủ ý

- Trả lời thẳng vào câu hỏi của đề, mỗi ý chỉ nói một lần, không mở bài, không tóm tắt lại ở cuối.
- Đủ ý nghĩa là trả lời hết mọi vế của câu hỏi và bám theo gợi ý (hint) trong đề. Ý nào không phục vụ câu hỏi thì bỏ.
- Không sửa khung LaTeX hay code có sẵn, chỉ điền vào phần trống hoặc TODO.

## 2. Luôn dùng skill humanizer

- Viết xong phần văn xuôi nào thì chạy skill `/humanizer` (`anthropic-skills:humanizer`) cho phần đó trước khi ghi vào file .tex.
- Văn phong tự nhiên: không dùng gạch đầu dòng kiểu "**Nhãn:** nội dung", không dùng dấu gạch ngang dài (em dash), không dùng từ sáo rỗng hay câu phóng đại.
- Humanizer chỉ sửa cách diễn đạt. Không được thêm ý, bớt ý hay thay đổi số liệu.

## 3. Câu hỏi lý thuyết: dẫn chứng với ít nguồn nhất có thể

- Câu hỏi kiểu giải thích hoặc "vì sao" thì trả lời bằng lý thuyết có dẫn chứng, không kể lại quá trình chạy thử nghiệm.
- Dùng số nguồn tối thiểu đủ để chứng minh luận điểm, thường là 1 nguồn cho mỗi câu hỏi. Chỉ thêm nguồn thứ hai khi một nguồn không đủ.
- Ưu tiên dùng lại nguồn đã có trong `reference_01.bib` trước khi thêm nguồn mới.
- Ưu tiên nguồn gốc, có thẩm quyền: tiêu chuẩn (CIE, IEC), bằng sáng chế, sách giáo khoa, tài liệu chính thức. Tránh blog và diễn đàn.
- Mỗi nguồn mới phải được kiểm chứng (mở được link hoặc DOI, nội dung đúng với điều được trích) rồi mới thêm vào `reference_01.bib` và trích bằng `\cite{}`.

## 4. Phần cài đặt (code)

- Đưa code dạng listing, khớp nguyên văn với code trong repo, kèm vài con số chính.
- Mọi số liệu và hình ảnh phải lấy từ việc chạy code thật.
- Máy có cài LaTeX.
