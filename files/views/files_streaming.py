def stream_file(file_object, chunk_size=1024 * 1024):
    try:
        while chunk := file_object.read(chunk_size):
            yield chunk
    finally:
        file_object.close()
