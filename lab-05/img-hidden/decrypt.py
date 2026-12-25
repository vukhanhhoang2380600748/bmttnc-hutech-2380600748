import sys
from PIL import Image

END_MARKER = '1111111111111110'


def decode_image(encoded_image_path):
    img = Image.open(encoded_image_path).convert('RGB')
    width, height = img.size
    binary_message = ""

    for row in range(height):
        for col in range(width):
            pixel = img.getpixel((col, row))

            for color_channel in range(3):
                binary_message += format(pixel[color_channel], '08b')[-1]

    # Tìm dấu kết thúc thông điệp END_MARKER (khớp với encrypt.py)
    end_idx = binary_message.find(END_MARKER)
    if end_idx != -1:
        binary_message = binary_message[:end_idx]

    message = ""
    for i in range(0, len(binary_message), 8):
        byte = binary_message[i:i + 8]
        if len(byte) < 8:
            break
        char = chr(int(byte, 2))
        if char == '\0':  # Kết thúc thông điệp khi gặp dấu '\0'
            break
        message += char

    return message


def main():
    if len(sys.argv) != 2:
        print("Usage: python decrypt.py <encoded_image_path>")
        return

    encoded_image_path = sys.argv[1]
    decoded_message = decode_image(encoded_image_path)
    print("Decoded message:", decoded_message)


if __name__ == "__main__":
    main()
