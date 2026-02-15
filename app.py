from __future__ import annotations

import io
import zipfile
from pathlib import Path

import fitz  # PyMuPDF
import streamlit as st


def _color_to_rgb(color: int | None) -> tuple[float, float, float]:
    if not color:
        return (0.0, 0.0, 0.0)
    red = (color >> 16) & 255
    green = (color >> 8) & 255
    blue = color & 255
    return (red / 255.0, green / 255.0, blue / 255.0)


def convert_pdf_to_text_only(pdf_bytes: bytes) -> bytes:
    source_document = fitz.open(stream=pdf_bytes, filetype="pdf")
    output_document = fitz.open()

    try:
        for source_page in source_document:
            destination_page = output_document.new_page(
                width=source_page.rect.width,
                height=source_page.rect.height,
            )
            page_data = source_page.get_text("dict")

            for block in page_data.get("blocks", []):
                if block.get("type") != 0:
                    continue

                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "")
                        origin = span.get("origin")
                        if not text or not origin:
                            continue

                        font_size = max(float(span.get("size", 10.0)), 0.1)
                        color = _color_to_rgb(span.get("color"))
                        destination_page.insert_text(
                            fitz.Point(origin[0], origin[1]),
                            text,
                            fontsize=font_size,
                            fontname="helv",
                            color=color,
                        )

        return output_document.tobytes(garbage=4, clean=True, deflate=True)
    finally:
        output_document.close()
        source_document.close()


def build_zip(results: list[tuple[str, bytes]]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename, content in results:
            zf.writestr(filename, content)
    return buffer.getvalue()


def main() -> None:
    st.set_page_config(page_title="PDF Text-Only Converter", page_icon=":page_facing_up:")
    st.title("PDF Text-Only Converter")
    st.write(
        "Upload one or more PDFs. This app removes embedded images while preserving "
        "the original text layout and page structure."
    )

    uploaded_files = st.file_uploader(
        "Select PDF files",
        type=["pdf"],
        accept_multiple_files=True,
    )
    uploaded_files = uploaded_files or []

    if "file_signature" not in st.session_state:
        st.session_state.file_signature = ()
        st.session_state.results = []
        st.session_state.errors = []

    current_signature = tuple((uploaded_file.name, uploaded_file.size) for uploaded_file in uploaded_files)
    if current_signature != st.session_state.file_signature:
        st.session_state.file_signature = current_signature
        st.session_state.results = []
        st.session_state.errors = []

    if uploaded_files and st.button("Convert to text-only PDFs"):
        results: list[tuple[str, bytes]] = []
        errors: list[str] = []
        progress = st.progress(0.0, text="Starting conversion...")

        for index, uploaded_file in enumerate(uploaded_files, start=1):
            progress.progress(
                (index - 1) / len(uploaded_files),
                text=f"Converting {uploaded_file.name}...",
            )

            try:
                converted = convert_pdf_to_text_only(uploaded_file.getvalue())
                output_name = f"{Path(uploaded_file.name).stem}_text_only.pdf"
                results.append((output_name, converted))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{uploaded_file.name}: {exc}")

        progress.progress(1.0, text="Conversion complete.")
        st.session_state.results = results
        st.session_state.errors = errors

    if st.session_state.errors:
        st.error("Some files could not be processed:")
        for error in st.session_state.errors:
            st.write(f"- {error}")

    if st.session_state.results:
        st.success(f"Converted {len(st.session_state.results)} file(s).")
        for index, (filename, content) in enumerate(st.session_state.results, start=1):
            st.download_button(
                label=f"Download {filename}",
                data=content,
                file_name=filename,
                mime="application/pdf",
                key=f"download-single-{index}-{filename}",
            )

        if len(st.session_state.results) > 1:
            zip_bytes = build_zip(st.session_state.results)
            st.download_button(
                label="Download all as ZIP",
                data=zip_bytes,
                file_name="text_only_pdfs.zip",
                mime="application/zip",
                key="download-all-zip",
            )
    elif uploaded_files:
        st.info("Click 'Convert to text-only PDFs' to process your files.")
    else:
        st.info("Upload PDF files to begin.")


if __name__ == "__main__":
    main()
