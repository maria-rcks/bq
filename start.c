/* The mark that all tools written in Blood carry, by which others know them. */

/* The linker puts notes first in the file, and strip keeps them because they are loaded with the program. */
__attribute__((used, section(".note.blood-tool"), aligned(4))) static const struct { unsigned name, text, kind; char who[12], what[8]; } mark = {
    sizeof "blood-tool", sizeof "bstream", 1, "blood-tool", "bstream"};
