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

- Báo cáo chỉ trả lời các câu trong phần Report của đề. Không viết mục Implementation riêng, không đưa listing code nếu câu hỏi không cần.
- Khi một câu trả lời cần trích code thì trích nguyên văn từ code trong repo.
- Mọi số liệu và hình ảnh phải lấy từ việc chạy code thật.
- File code của đề chỉ điền phần TODO. Mọi file tạo thêm ngoài các file sẵn có (script đo đạc, in số liệu, vẽ hình phục vụ báo cáo và đầu ra của chúng) đặt chung trong thư mục `extras/`.
- Báo cáo không nhắc tới các file trong `extras/`. File sẵn có (code của đề, file .tex) không được import hay gọi tới chúng; hình cần cho báo cáo thì chép vào `Bao_cao/Figures_01/`.
- Máy có cài LaTeX.
