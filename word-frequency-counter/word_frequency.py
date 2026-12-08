"""
Word Frequency Counter

Time Complexity: O(C + U log U)
- Reading the file and extracting words processes all C characters once: O(C).
- Counting frequencies in a dictionary (hash table) takes O(1) average per word.
- Sorting U unique words in descending order (Timsort) takes O(U log U).

Space Complexity: O(U + L)
- The file is read line by line, keeping only the current line (L chars) in memory.
- The frequency dictionary and sorted list store only the U unique words.
"""

import re
import sys


def count_word_frequency(file_path):
    total_words = 0
    total_chars = 0
    frequencies = {}

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            clean_line = line.rstrip("\r\n")
            total_chars += len(clean_line)

            for word in re.findall(r"\w+", clean_line.lower()):
                total_words += 1
                frequencies[word] = frequencies.get(word, 0) + 1

    histogram = sorted(frequencies.items(), key=lambda item: item[1], reverse=True)
    return total_words, total_chars, histogram


def main():
    if len(sys.argv) != 2:
        print("Usage: python word_frequency.py <file_path>", file=sys.stderr)
        sys.exit(1)

    try:
        words, chars, histogram = count_word_frequency(sys.argv[1])
    except (FileNotFoundError, IsADirectoryError, PermissionError, UnicodeDecodeError) as error:
        print(f"Error reading file: {error}", file=sys.stderr)
        sys.exit(1)

    print(f"{words} words")
    print(f"{chars} characters\n")
    for word, count in histogram:
        print(f"{word}: {count}")


if __name__ == "__main__":
    main()
