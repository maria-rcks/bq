#!/bin/bash
# Compare file bindings, including jq's name in diagnostics and its exit status.
set -eu
old=$1 new=$2
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export HOME=$d
printf '1 2\n' > "$d/data"
mkfifo "$d/fifo"
ln -s fifo "$d/link"
ln -s data "$d/file"

run() { timeout 5 bash -c 'exec -a jq "$@"' _ "$bin" -cn "$@"; }
native() { run "$@"; }
# Make fresh pipes for each program. A second open of the FIFO would wait forever.
call() {
    case "$1" in
        slurp) native --slurpfile x <(cat "$d/data") '$x' ;;
        first) printf '{"id":1}\n{"id":2}\n' | native --slurpfile rows /dev/stdin '$rows[0]' ;;
        last) native --slurpfile rows <(printf '1\n'; sleep .02; printf '2\n') '$rows[-1]' ;;
        second) printf '1 2 3 4\n' | native -e --slurpfile rows /dev/stdin '$rows[1]' ;;
        penultimate) native -e --slurpfile rows <(printf '1 2\n'; sleep .02; printf '3 4\n') '$rows[-2]' ;;
        missing) native -e --slurpfile rows <(cat "$d/data") '$rows[2]' ;;
        before_start) native -e --slurpfile rows <(cat "$d/data") '$rows[-3]' ;;
        upper) native -e --slurpfile rows <(:) '$rows[536870911]' ;;
        lower) native -e --slurpfile rows <(:) '$rows[-536870911]' ;;
        bad_tail) native --slurpfile rows <(printf '1 2 3\n{') '$rows[1]' ;;
        empty) native -e --slurpfile rows <(:) '$rows[-1]' ;;
        broken) native --slurpfile rows <(printf '1\n{') '$rows[0]' ;;
        each) native -e --slurpfile rows <(printf 'null\n'; sleep .02; printf '{"id":2}\n') '$rows[]' ;;
        none) native -e --slurpfile rows <(:) '$rows[]' ;;
        null) printf '1\nnull\n' | native -e --slurpfile rows /dev/stdin '$rows[]' ;;
        tail) printf '%4096s{' '1 ' | native --slurpfile rows /dev/stdin '$rows[]' ;;
        optional_each) native -e --slurpfile rows <(printf 'null\n'; sleep .02; printf '2\n') '$rows[]?' ;;
        optional_none) native -e --slurpfile rows <(:) '$rows[]?' ;;
        optional_first) native -e --slurpfile rows <(cat "$d/data") '$rows[0]?' ;;
        optional_missing) native -e --slurpfile rows <(:) '$rows[1]?' ;;
        optional_negative) native -e --slurpfile rows <(cat "$d/data") '$rows[-2]?' ;;
        optional_tail) printf '1 2\n{' | native --slurpfile rows /dev/stdin '$rows[0]?' ;;
        field) printf '{"id":1}\n{"id":2}\n' | native -e --slurpfile rows /dev/stdin '$rows[0].id' ;;
        field_last) native -er --slurpfile rows <(printf '{}\n'; sleep .02; printf '{"user_2":"last"}\n') '$rows[-1].user_2' ;;
        field_missing) native -e --slurpfile rows <(printf '{}\n') '$rows[0].id' ;;
        field_empty) native -e --slurpfile rows <(:) '$rows[-2].id' ;;
        field_false) native -e --slurpfile rows <(printf '{"id":false}\n') '$rows[0].id' ;;
        field_null) native -e --slurpfile rows <(printf 'null\n') '$rows[0].id' ;;
        field_number) native -e --slurpfile rows <(cat "$d/data") '$rows[-2].id' ;;
        field_array) native --slurpfile rows <(printf '{} []\n') '$rows[1].id' ;;
        field_tail) printf '%4096s{' '{"id":1}' | native -e --slurpfile rows /dev/stdin '$rows[0].id' ;;
        opt_field) native -e --slurpfile rows <(printf '{}\n'; sleep .02; printf '{"id":2}\n') '$rows[-1].id?' ;;
        opt_false) printf '{"id":false}\n' | native -e --slurpfile rows /dev/stdin '$rows[0].id?' ;;
        opt_null) native -e --slurpfile rows <(printf '{"id":null}\n') '$rows[0].id?' ;;
        opt_missing) native -e --slurpfile rows <(printf '{}\n') '$rows[0].id?' ;;
        opt_empty) native -e --slurpfile rows <(:) '$rows[-1].id?' ;;
        opt_scalar) native -e --slurpfile rows <(printf 'false\n') '$rows[0].id?' ;;
        opt_array) native -e --slurpfile rows <(printf '[] {}\n') '$rows[-2].id?' ;;
        opt_tail) printf '%4096s{' 'false ' | native -e --slurpfile rows /dev/stdin '$rows[0].id?' ;;
        index_field) printf '{"id":1}\n' | native -e --slurpfile rows /dev/stdin '$rows[0]?.id' ;;
        index_last) native -e --slurpfile rows <(printf '{}\n'; sleep .02; printf '{"id":false}\n') '$rows[-1]?.id?' ;;
        index_empty) native -e --slurpfile rows <(:) '$rows[0]?.id' ;;
        index_null) native -e --slurpfile rows <(printf 'null\n') '$rows[-1]?.id?' ;;
        index_error) native -e --slurpfile rows <(cat "$d/data") '$rows[-2]?.id' ;;
        index_skip) native -e --slurpfile rows <(cat "$d/data") '$rows[-2]?.id?' ;;
        index_tail) printf '%4096s{' '{"id":1}' | native -e --slurpfile rows /dev/stdin '$rows[0]?.id?' ;;
        each_field) native -e --slurpfile rows <(printf '{"id":false} 1 null {}\n'; sleep .02; printf '{"id":2} false\n') '$rows[].id?' ;;
        each_false) printf '{"id":1} {"id":false} 2\n' | native -e --slurpfile rows /dev/stdin '$rows[]?.id?' ;;
        each_null) native -e --slurpfile rows <(printf '{"id":1} null []\n') '$rows[].id?' ;;
        each_skip) native -e --slurpfile rows <(printf '1 "text" false []\n') '$rows[]?.id?' ;;
        each_empty) native -e --slurpfile rows <(:) '$rows[].id?' ;;
        each_tail) printf '%4096s{' '{"id":1}' | native -e --slurpfile rows /dev/stdin '$rows[]?.id?' ;;
        strict_each) printf '{"id":1} null {} {"id":false}\n' | native -e --slurpfile x /dev/stdin '$x[].id' ;;
        strict_last) native -er --slurpfile x <(printf '{} {"user_2":"last"}\n') '$x[]?.user_2' ;;
        strict_empty) native -e --slurpfile x <(:) '$x[].id' ;;
        strict_number) printf '{"id":1} null 42 {"id":2}\n' | native -e --slurpfile x /dev/stdin '$x[].id' ;;
        strict_array) native --slurpfile x <(printf '{"id":false}\n'; sleep .02; printf '[] {"id":2}\n') '$x[]?.id' ;;
        strict_tail) printf '%4096s{' '{"id":1} 42 ' | native -e --slurpfile x /dev/stdin '$x[].id' ;;
        key_each) native -e --slurpfile x <(printf '{"a-b":1} 2 null {}\n'; sleep .02; printf '{"a-b":false} []\n') '$x[]["a-b"]?' ;;
        key_first) printf '{"a-b":"ok"} false\n' | native -er --slurpfile x /dev/stdin '$x[0]["a-b"]?' ;;
        key_last) native -e --slurpfile x <(printf 'null {"a b":2}\n') '$x[-1]?["a b"]?' ;;
        key_missing) native -e --slurpfile x <(printf '{}\n') '$x[0]["a-b"]?' ;;
        key_skip) native -e --slurpfile x <(printf 'false\n') '$x[0]["a-b"]?' ;;
        key_tail) printf '%4096s{' '{"a-b":1}' | native -e --slurpfile x /dev/stdin '$x[]["a-b"]?' ;;
        quoted) printf '{"a-b":{"k":[1,2]}} []\n' | native -e --slurpfile x /dev/stdin '$x[0]["a-b"]' ;;
        quoted_last) native -er --slurpfile x <(printf 'null\n'; sleep .02; printf '{"a-b":"last"}\n') '$x[-1]["a-b"]' ;;
        quoted_missing) native -e --slurpfile x <(printf '{}\n') '$x[0]["a-b"]' ;;
        quoted_null) native -e --slurpfile x <(printf 'null\n') '$x[-1]["a-b"]' ;;
        quoted_number) native -e --slurpfile x <(cat "$d/data") '$x[0]["a-b"]' ;;
        quoted_array) native --slurpfile x <(printf '{} []\n') '$x[-1]["a-b"]' ;;
        quoted_short) native --slurpfile x <(printf 'false\n') '$x[0]["0123456789-123456789012345678"]' ;;
        quoted_long) native --slurpfile x <(printf '"s"\n') '$x[0]["0123456789-1234567890123456789"]' ;;
        quoted_tail) printf '%4096s{' '{"a-b":1}' | native -e --slurpfile x /dev/stdin '$x[0]["a-b"]' ;;
        quoted_each) printf '{"a-b":1} {} null {"a-b":false}\n' | native -e --slurpfile x /dev/stdin '$x[]["a-b"]' ;;
        quoted_rows) native -er --slurpfile x <(printf '{}\n'; sleep .02; printf '{"a-b":"last"}\n') '$x[]?["a-b"]' ;;
        quoted_scalar) printf '{"a-b":1} null 42 {"a-b":2}\n' | native -e --slurpfile x /dev/stdin '$x[]["a-b"]' ;;
        quoted_list) native --slurpfile x <(printf '{"a-b":false} [] {}\n') '$x[]?["a-b"]' ;;
        quoted_29) native -e --slurpfile x <(printf '{} false\n') '$x[]["0123456789-123456789012345678"]' ;;
        quoted_30) native -e --slurpfile x <(printf '{} false\n') '$x[]["0123456789-1234567890123456789"]' ;;
        quoted_bad) printf '%4096s{' '{"a-b":1} 42 ' | native -e --slurpfile x /dev/stdin '$x[]["a-b"]' ;;
        nested_each) printf '{"user":{"id":1}} {} null {"user":null} {"user":{"id":false}}\n' | native -e --slurpfile x /dev/stdin '$x[].user.id' ;;
        nested_first) native -er --slurpfile x <(printf '{"user":{"id":"ok"}} 42\n') '$x[0].user.id' ;;
        nested_last) native -e --slurpfile x <(printf '{} {"a-b":{"id":2}}\n') '$x[-1]?["a-b"].id' ;;
        nested_missing) native -e --slurpfile x <(:) '$x[0].user.id' ;;
        nested_skip) native -e --slurpfile x <(printf '1 {"user":false}\n'; sleep .02; printf '{"user":{"id":3}}\n') '$x[]?.user?.id?' ;;
        nested_empty) native -e --slurpfile x <(printf '{"user":[]}\n') '$x[0].user.id?' ;;
        nested_outer) printf '{"user":{"id":1}} 42 {"user":[]}\n' | native -e --slurpfile x /dev/stdin '$x[].user.id?' ;;
        nested_inner) printf '{"user":{"id":1}} {"user":[]} 42\n' | native --slurpfile x /dev/stdin '$x[].user?.id' ;;
        nested_tail) printf '%4096s{' '{"user":{"id":1}} 42 ' | native -e --slurpfile x /dev/stdin '$x[].user.id' ;;
        three_each) printf '{"pull_request":{"head":{"sha":"abc"}}} {} null {"pull_request":null} {"pull_request":{"head":{}}}\n' | native -e --slurpfile x /dev/stdin '$x[].pull_request.head.sha' ;;
        three_first) native -er --slurpfile x <(printf '{"pull_request":{"head":{"sha":"abc"}}}\n'; sleep .02; printf '42\n') '$x[0].pull_request.head.sha' ;;
        three_last) native -e --slurpfile x <(printf '{} {"a-b":{"id":{"name":"last"}}}\n') '$x[-1]?["a-b"].id.name' ;;
        three_skip) native -e --slurpfile x <(printf '42 {"user":true} {"user":{"id":{"name":false}}} {"user":{"id":[]}}\n') '$x[]?.user?.id?.name?' ;;
        three_empty) native -e --slurpfile x <(printf '{"user":{"id":[]}}\n') '$x[0].user.id.name?' ;;
        three_outer) printf '{"a":{"b":{"c":1}}} 42 {}\n' | native -e --slurpfile x /dev/stdin '$x[].a.b?.c?' ;;
        three_middle) printf '{"a":{"b":{"c":1}}} 42 {"a":false} {}\n' | native --slurpfile x /dev/stdin '$x[].a?.b.c?' ;;
        three_inner) printf '{"a":{"b":{"c":1}}} {"a":false} {"a":{"b":[]}} {}\n' | native -e --slurpfile x /dev/stdin '$x[].a?.b?.c' ;;
        three_tail) printf '%4096s{' '{"a":{"b":{"c":1}}} 42 ' | native -e --slurpfile x /dev/stdin '$x[].a.b.c' ;;
        files_each) printf '{"files":[1,2]} {} null {"files":[]}\n' | native -e --slurpfile x /dev/stdin '$x[].files[0]' ;;
        files_last) native -er --slurpfile x <(printf '{"files":["a","b"]}\n'; sleep .02; printf '42\n') '$x[0].files[-1]' ;;
        files_skip) native -e --slurpfile x <(printf '1 {"files":false} {"files":[1,2]}\n') '$x[]?.files?[-2]?' ;;
        files_empty) native -e --slurpfile x <(printf '{"files":{}}\n') '$x[0].files[0]?' ;;
        files_missing) native -e --slurpfile x <(printf '{}\n') '$x[-1].files[-1]' ;;
        files_upper) native -e --slurpfile x <(printf '{"files":[1]}\n') '$x[0].files[536870911]' ;;
        files_lower) native -e --slurpfile x <(printf '{"files":[1]}\n') '$x[].files[-536870911]' ;;
        files_outer) printf '{"files":[1]} 42 {"files":[2]}\n' | native -e --slurpfile x /dev/stdin '$x[].files[0]?' ;;
        files_inner) printf '{"files":[1]} {"files":"bad"} 42\n' | native --slurpfile x /dev/stdin '$x[].files?[-1]' ;;
        files_tail) printf '%4096s{' '{"files":[1]} 42 ' | native -e --slurpfile x /dev/stdin '$x[].files[0]' ;;
        rows_first) printf '[1,2] [] null [false]\n' | native -e --slurpfile x /dev/stdin '$x[][0]' ;;
        rows_last) native -er --slurpfile x <(printf '["a","b"]\n'; sleep .02; printf '42\n') '$x[0][-1]' ;;
        rows_skip) native -e --slurpfile x <(printf '1 [] null [1,2] {}\n') '$x[]?[-1]?' ;;
        rows_empty) native -e --slurpfile x <(printf '{}\n') '$x[-1]?[0]?' ;;
        rows_upper) native -e --slurpfile x <(printf '[1]\n') '$x[][536870911]' ;;
        rows_lower) native -e --slurpfile x <(printf '[1]\n') '$x[0][-536870911]' ;;
        rows_error) printf '[1] null 42 [2]\n' | native -e --slurpfile x /dev/stdin '$x[][0]' ;;
        rows_object) native --slurpfile x <(printf '[false] {} [2]\n') '$x[]?[-1]' ;;
        rows_tail) printf '%4096s{' '[1] 42 ' | native -e --slurpfile x /dev/stdin '$x[][0]' ;;
        item_each) printf '[{"id":1}] [] null [{}] [{"id":false}]\n' | native -e --slurpfile x /dev/stdin '$x[][0].id' ;;
        item_last) native -er --slurpfile x <(printf '[{},{"name":"last"}]\n'; sleep .02; printf '42\n') '$x[0][-1].name' ;;
        item_skip) native -e --slurpfile x <(printf '1 [false] [{"id":2}]\n') '$x[]?[-1]?.id?' ;;
        item_empty) native -e --slurpfile x <(printf '[false]\n') '$x[0][0].id?' ;;
        item_upper) native -e --slurpfile x <(printf '[{}]\n') '$x[][536870911].id' ;;
        item_lower) native -e --slurpfile x <(printf '[{}]\n') '$x[0][-536870911].id' ;;
        item_row_error) printf '[{"id":1}] 42 [false]\n' | native -e --slurpfile x /dev/stdin '$x[][0].id?' ;;
        item_field_error) printf '[{"id":1}] [false] 42\n' | native --slurpfile x /dev/stdin '$x[][0]?.id' ;;
        item_tail) printf '%4096s{' '[{"id":1}] [false] ' | native -e --slurpfile x /dev/stdin '$x[][0].id' ;;
        cells_each) printf '[[1,2]] [] null [[]] [[false]]\n' | native -e --slurpfile x /dev/stdin '$x[][0][-1]' ;;
        cells_first) native -er --slurpfile x <(printf '[["a","b"]]\n'; sleep .02; printf '42\n') '$x[0][0][1]' ;;
        cells_skip) native -e --slurpfile x <(printf '1 [false] [[1,2]]\n') '$x[]?[0]?[-1]?' ;;
        cells_empty) native -e --slurpfile x <(printf '[false]\n') '$x[-1][-1][0]?' ;;
        cells_bounds) native -e --slurpfile x <(printf '[[1]]\n') '$x[][536870911][-536870911]' ;;
        cells_outer) printf '[[1]] 42 [false]\n' | native -e --slurpfile x /dev/stdin '$x[][0][0]?' ;;
        cells_inner) printf '[[1]] [false] 42\n' | native --slurpfile x /dev/stdin '$x[][0]?[-1]' ;;
        cells_tail) printf '%4096s{' '[[1]] [false] ' | native -e --slurpfile x /dev/stdin '$x[][0][-1]' ;;
        lengths) printf 'null "é😀" [] [1,2] {"a":1} -2.50 -0 1e-12\n' | native -e --slurpfile x /dev/stdin '$x[] | length' ;;
        length_first) native -e --slurpfile x <(printf '"abc"\n'; sleep .02; printf 'true\n') '$x[0] | length' ;;
        length_last) native -e --slurpfile x <(printf 'true -42\n') '$x[-1]? | length' ;;
        length_missing) native -e --slurpfile x <(:) '$x[0] | length' ;;
        length_empty) native -e --slurpfile x <(:) '$x[]? | length' ;;
        length_bool) printf '[1] null false 2\n' | native -e --slurpfile x /dev/stdin '$x[]? | length' ;;
        length_error) native --slurpfile x <(printf 'true\n') '$x[0]? | length' ;;
        length_tail) printf '%4096s{' '[] true ' | native -e --slurpfile x /dev/stdin '$x[] | length' ;;
        length_late) printf '%4096s{' '"abc" ' | native -e --slurpfile x /dev/stdin '$x[0] | length' ;;
        field_lengths) printf '{"id":"é😀"} {"id":[1,2]} {"id":-2.5} {"id":null} null {}\n' | native -e --slurpfile x /dev/stdin '$x[].id | length' ;;
        field_length_first) native -e --slurpfile x <(printf '{"id":{"k":1}}\n'; sleep .02; printf '42\n') '$x[0].id | length' ;;
        field_length_key) native -e --slurpfile x <(printf '{"a-b":"abc"} {}\n') '$x[]?["a-b"] | length' ;;
        field_length_skip) native -e --slurpfile x <(printf '42 {"id":"ok"} []\n') '$x[].id? | length' ;;
        field_length_empty) native -e --slurpfile x <(printf '42\n') '$x[-1]?.id? | length' ;;
        field_length_row) printf '{"id":"ok"} 42 {}\n' | native -e --slurpfile x /dev/stdin '$x[].id | length' ;;
        field_length_bool) printf '{"id":[1]} {"id":false} {}\n' | native --slurpfile x /dev/stdin '$x[].id? | length' ;;
        field_length_tail) printf '%4096s{' '{"id":"ok"} 42 ' | native -e --slurpfile x /dev/stdin '$x[].id | length' ;;
        item_lengths) printf '["é😀"] [[1,2]] [-2.5] [null] [] null\n' | native -e --slurpfile x /dev/stdin '$x[][0] | length' ;;
        item_length_last) native -e --slurpfile x <(printf '[false,{"k":1}]\n'; sleep .02; printf '42\n') '$x[0][-1] | length' ;;
        item_length_missing) native -e --slurpfile x <(:) '$x[0][-1] | length' ;;
        item_length_skip) native -e --slurpfile x <(printf '42 ["ok"] {}\n') '$x[]?[-1]? | length' ;;
        item_length_empty) native -e --slurpfile x <(printf '42\n') '$x[-1]?[0]? | length' ;;
        item_length_row) printf '[[1]] 42 []\n' | native -e --slurpfile x /dev/stdin '$x[][0] | length' ;;
        item_length_bool) printf '[1] [false] []\n' | native --slurpfile x /dev/stdin '$x[][0]? | length' ;;
        item_length_tail) printf '%4096s{' '[[1]] 42 ' | native -e --slurpfile x /dev/stdin '$x[][0] | length' ;;
        nested_lengths) printf '42 {"user":{"id":"é😀"}} null {} {"user":null} {"user":{}} {"user":{"id":null}}\n' | native -e --slurpfile x /dev/stdin '$x[].user?.id | length' ;;
        nested_length_key) native -e --slurpfile x <(printf '{"a-b":{"full name":[1,2]}}\n'; sleep .02; printf '42\n') '$x[0]["a-b"]["full name"] | length' ;;
        nested_length_skip) native -e --slurpfile x <(printf '42 {"user":{"id":-2.5}} {"user":true}\n') '$x[]?.user?.id? | length' ;;
        nested_length_empty) native -e --slurpfile x <(printf '{"user":[]}\n') '$x[-1]?.user.id? | length' ;;
        nested_length_row) printf '{"user":{"id":[1]}} 42 {}\n' | native -e --slurpfile x /dev/stdin '$x[].user.id? | length' ;;
        nested_length_inner) printf '{"user":{"id":1}} 42 {"user":true} {}\n' | native --slurpfile x /dev/stdin '$x[].user?.id | length' ;;
        nested_length_bool) printf '{} {"user":{"id":false}} {}\n' | native -e --slurpfile x /dev/stdin '$x[].user?.id? | length' ;;
        nested_length_tail) printf '%4096s{' '{"user":{"id":1}} 42 ' | native -e --slurpfile x /dev/stdin '$x[].user.id | length' ;;
        array_lengths) printf '{"user":["é😀"]} null {} {"user":null} {"user":[]} {"user":[null]}\n' | native -e --slurpfile x /dev/stdin '$x[].user[0] | length' ;;
        array_length_last) native -e --slurpfile x <(printf '{"a-b":[false,[1,2]]}\n'; sleep .02; printf '42\n') '$x[0]["a-b"][-1] | length' ;;
        array_length_skip) native -e --slurpfile x <(printf '42 {"user":[-2.5]} {"user":true}\n') '$x[]?.user?[-1]? | length' ;;
        array_length_empty) native -e --slurpfile x <(printf '{"user":{}}\n') '$x[-1]?.user[0]? | length' ;;
        array_length_row) printf '{"user":[1]} 42 {}\n' | native -e --slurpfile x /dev/stdin '$x[].user[0]? | length' ;;
        array_length_index) printf '{"user":[1]} 42 {"user":true} {}\n' | native --slurpfile x /dev/stdin '$x[].user?[0] | length' ;;
        array_length_bool) printf '{} {"user":[false]} {}\n' | native -e --slurpfile x /dev/stdin '$x[].user?[0]? | length' ;;
        array_length_tail) printf '%4096s{' '{"user":[1]} 42 ' | native -e --slurpfile x /dev/stdin '$x[].user[0] | length' ;;
        indexed_lengths) printf '[{"id":"é😀"}] null [] [null] [{}] [{"id":null}]\n' | native -e --slurpfile x /dev/stdin '$x[][0].id | length' ;;
        indexed_last) native -e --slurpfile x <(printf '[false,{"id":[1,2]}]\n'; sleep .02; printf '42\n') '$x[0][-1]?.id? | length' ;;
        indexed_skip) native -e --slurpfile x <(printf '42 [{"a-b":-2.5}] [true]\n') '$x[]?[-1]?["a-b"]? | length' ;;
        indexed_empty) native -e --slurpfile x <(printf '[42]\n') '$x[-1]?[0].id? | length' ;;
        indexed_upper) native -e --slurpfile x <(printf '[{}]\n') '$x[][536870911].id | length' ;;
        indexed_lower) native -e --slurpfile x <(printf '[{}]\n') '$x[0][-536870911].id | length' ;;
        indexed_row) printf '[{"id":1}] 42 []\n' | native -e --slurpfile x /dev/stdin '$x[][0].id? | length' ;;
        indexed_field) printf '[{"id":1}] 42 [true] []\n' | native --slurpfile x /dev/stdin '$x[][0]?.id | length' ;;
        indexed_bool) printf '[] [{"id":false}] []\n' | native -e --slurpfile x /dev/stdin '$x[][0]?.id? | length' ;;
        indexed_tail) printf '%4096s{' '[{"id":1}] 42 ' | native -e --slurpfile x /dev/stdin '$x[][0].id | length' ;;
        cell_lengths) printf '[[1,"é😀"]] null [] [null] [[]] [[1,null]]\n' | native -e --slurpfile x /dev/stdin '$x[][0][1] | length' ;;
        cell_last) native -e --slurpfile x <(printf '[[false,[1,2]]]\n'; sleep .02; printf '42\n') '$x[0][0][-1] | length' ;;
        cell_skip) native -e --slurpfile x <(printf '42 [[-2.5]] [true]\n') '$x[]?[0]?[-1]? | length' ;;
        cell_empty) native -e --slurpfile x <(printf '[42]\n') '$x[-1]?[-1][0]? | length' ;;
        cell_bounds) native -e --slurpfile x <(printf '[[1]]\n') '$x[][536870911][-536870911] | length' ;;
        cell_outer) printf '[[1]] 42 []\n' | native -e --slurpfile x /dev/stdin '$x[][0][0]? | length' ;;
        cell_inner) printf '[[1]] 42 [true] []\n' | native --slurpfile x /dev/stdin '$x[][0]?[0] | length' ;;
        cell_bool) printf '[] [[false]] []\n' | native -e --slurpfile x /dev/stdin '$x[][0]?[-1]? | length' ;;
        cell_tail) printf '%4096s{' '[[1]] 42 ' | native -e --slurpfile x /dev/stdin '$x[0][0][-1] | length' ;;
        raw) native --rawfile x <(printf 'a\0b\n') '$x' ;;
        length) printf '%131072s' a | native --rawfile x /dev/stdin '$x | length' ;;
        split) native --slurpfile x <(printf '%4094s' ' '; printf '"abc"\ntrue') '$x | length' ;;
        boundary) native --slurpfile x <(printf '%4096s' '1 2') '$x' ;;
        unicode) native --rawfile x <(printf '%4095s\xf0\x9f\x94\xa5' '') '$x' ;;
        invalid) native --rawfile x <(printf '%4094s\xe2abc' '') '$x' ;;
        both) run --slurpfile x <(cat "$d/data") --rawfile y <(printf 'a\0b\n') 'def f: [$x,$y]; f' ;;
        bad) native --slurpfile x <(printf '1 {') '$x' ;;
        earlier) run --slurpfile x <(printf '1 {') --rawfile y "$d/missing" '$undefined' ;;
        later) run --rawfile x <(cat "$d/data") --slurpfile y <(printf '{') '$x' ;;
        args) run --rawfile x <(cat "$d/data") '$ARGS.named' ;;
        stdin) printf '%131072s' a | run --rawfile x /dev/stdin 'def f: $x; f | length' ;;
        fifo|direct)
            timeout 5 bash -c 'cat "$1" > "$2"' _ "$d/data" "$d/fifo" &
            if [ "$1" = direct ]; then native --slurpfile x "$d/link" '$x'
            else run --slurpfile x "$d/link" 'def f: $x; f'; fi ;;
        regular) native --slurpfile x "$d/data" --rawfile y "$d/file" '[$x,$y]' ;;
        ignored) native --arg x kept --rawfile x "$d/fifo" '$x' ;;
    esac
}
for name in slurp first last second penultimate missing before_start upper lower bad_tail empty broken \
            each none null tail optional_each optional_none optional_first optional_missing optional_negative optional_tail \
            field field_last field_missing field_empty field_false field_null field_number field_array field_tail \
            opt_field opt_false opt_null opt_missing opt_empty opt_scalar opt_array opt_tail \
            index_field index_last index_empty index_null index_error index_skip index_tail \
            each_field each_false each_null each_skip each_empty each_tail \
            strict_each strict_last strict_empty strict_number strict_array strict_tail \
            key_each key_first key_last key_missing key_skip key_tail \
            quoted quoted_last quoted_missing quoted_null quoted_number quoted_array quoted_short quoted_long quoted_tail \
            quoted_each quoted_rows quoted_scalar quoted_list quoted_29 quoted_30 quoted_bad \
            nested_each nested_first nested_last nested_missing nested_skip nested_empty nested_outer nested_inner nested_tail \
            three_each three_first three_last three_skip three_empty three_outer three_middle three_inner three_tail \
            files_each files_last files_skip files_empty files_missing files_upper files_lower files_outer files_inner files_tail \
            rows_first rows_last rows_skip rows_empty rows_upper rows_lower rows_error rows_object rows_tail \
            item_each item_last item_skip item_empty item_upper item_lower item_row_error item_field_error item_tail \
            cells_each cells_first cells_skip cells_empty cells_bounds cells_outer cells_inner cells_tail \
            lengths length_first length_last length_missing length_empty length_bool length_error length_tail length_late \
            field_lengths field_length_first field_length_key field_length_skip field_length_empty field_length_row field_length_bool field_length_tail \
            item_lengths item_length_last item_length_missing item_length_skip item_length_empty item_length_row item_length_bool item_length_tail \
            nested_lengths nested_length_key nested_length_skip nested_length_empty nested_length_row nested_length_inner nested_length_bool nested_length_tail \
            array_lengths array_length_last array_length_skip array_length_empty array_length_row array_length_index array_length_bool array_length_tail \
            indexed_lengths indexed_last indexed_skip indexed_empty indexed_upper indexed_lower indexed_row indexed_field indexed_bool indexed_tail \
            cell_lengths cell_last cell_skip cell_empty cell_bounds cell_outer cell_inner cell_bool cell_tail \
            raw length split boundary unicode invalid both bad earlier later args stdin fifo direct regular ignored; do
    bin=$old want=0
    call "$name" > "$d/want" 2> "$d/error" || want=$?
    bin=$new got=0
    call "$name" > "$d/out" 2> "$d/err" || got=$?
    case "$name" in
        empty|null|missing|before_start|upper|lower|optional_missing) [ "$want" = 1 ] ;;
        field_missing|field_empty|field_false|field_null) [ "$want" = 1 ] ;;
        opt_false|opt_null|opt_missing|opt_empty) [ "$want" = 1 ] ;;
        index_last|index_empty|index_null) [ "$want" = 1 ] ;;
        each_false|each_null|strict_each) [ "$want" = 1 ] ;;
        key_each|key_missing) [ "$want" = 1 ] ;;
        quoted_missing|quoted_null|quoted_each) [ "$want" = 1 ] ;;
        nested_each|nested_missing|three_each|three_skip) [ "$want" = 1 ] ;;
        files_each|files_missing|files_upper|files_lower) [ "$want" = 1 ] ;;
        rows_first|rows_upper|rows_lower) [ "$want" = 1 ] ;;
        item_each|item_upper|item_lower) [ "$want" = 1 ] ;;
        cells_each|cells_bounds) [ "$want" = 1 ] ;;
        length_tail|length_late|field_length_tail|item_length_tail|nested_length_tail|array_length_tail) [ "$want" = 2 ] ;;
        indexed_tail|cell_tail) [ "$want" = 2 ] ;;
        quoted_tail|strict_tail|quoted_bad|nested_tail|three_tail|files_tail|rows_tail|item_tail|cells_tail) [ "$want" = 2 ] ;;
        bad|broken|tail|bad_tail|earlier|later|optional_tail|field_tail|opt_tail|index_tail|each_tail|key_tail) [ "$want" = 2 ] ;;
        none|optional_none|opt_scalar|opt_array|index_skip|each_skip|each_empty|key_skip) [ "$want" = 4 ] ;;
        strict_empty|nested_empty|three_empty|files_empty|rows_empty|item_empty|cells_empty) [ "$want" = 4 ] ;;
        length_empty|field_length_empty|item_length_empty|nested_length_empty|array_length_empty) [ "$want" = 4 ] ;;
        indexed_empty|cell_empty) [ "$want" = 4 ] ;;
        field_number|field_array|index_error|strict_number|strict_array) [ "$want" = 5 ] ;;
        quoted_number|quoted_array|quoted_short|quoted_long) [ "$want" = 5 ] ;;
        quoted_scalar|quoted_list|quoted_29|quoted_30) [ "$want" = 5 ] ;;
        nested_outer|nested_inner|files_outer|files_inner) [ "$want" = 5 ] ;;
        three_outer|three_middle|three_inner) [ "$want" = 5 ] ;;
        rows_error|rows_object|item_row_error|item_field_error) [ "$want" = 5 ] ;;
        cells_outer|cells_inner) [ "$want" = 5 ] ;;
        length_bool|length_error|field_length_row|field_length_bool) [ "$want" = 5 ] ;;
        item_length_row|item_length_bool) [ "$want" = 5 ] ;;
        nested_length_row|nested_length_inner|nested_length_bool) [ "$want" = 5 ] ;;
        array_length_row|array_length_index|array_length_bool) [ "$want" = 5 ] ;;
        indexed_row|indexed_field|indexed_bool) [ "$want" = 5 ] ;;
        cell_outer|cell_inner|cell_bool) [ "$want" = 5 ] ;;
        *) [ "$want" = 0 ] ;;
    esac
    if [ "$got" != "$want" ] || ! cmp "$d/want" "$d/out" || ! cmp "$d/error" "$d/err"; then
        echo "$name: expected exit $want, got $got" >&2
        cat "$d/err" >&2
        exit 1
    fi
done

# Keep a writer open. A full bad block is enough to fail, and the following
# bytes must still be there for the next reader.
for bin in "$old" "$new"; do
    exec 3<> "$d/fifo"
    printf ']%4095s' '' >&3
    got=0
    native --slurpfile x /dev/fd/3 '$x' > "$d/out" 2> "$d/err" || got=$?
    [ "$got" = 2 ] && [ ! -s "$d/out" ] || exit 1
    if [ "$bin" = "$old" ]; then cp "$d/err" "$d/error"; else cmp "$d/err" "$d/error"; fi
    exec 3<&-
    exec 3< <(printf ']%4095srest' '')
    got=0
    native --slurpfile x /dev/fd/3 '$x' > "$d/out" 2> "$d/err" || got=$?
    [ "$got" = 2 ] && [ ! -s "$d/out" ] || exit 1
    printf rest | cmp - /dev/fd/3
    exec 3<&-
done

# The engine takes what the fast paths leave, and it must still find every byte in the pipe.
alike() {
    for bin in "$old" "$new"; do
        got=0
        native "$1" x <(cat "$d/data") "$2" > "$d/out" 2> "$d/err" || got=$?
        sed -i 's#/dev/fd/[0-9]*#PIPE#g' "$d/err"
        if [ "$bin" = "$old" ]; then want=$got; mv "$d/out" "$d/out1"; mv "$d/err" "$d/err1"
        else [ "$got" = "$want" ] && cmp "$d/out1" "$d/out" && cmp "$d/err1" "$d/err" || { echo "not alike: $1 $2"; exit 1; }; fi
    done
}
alike --rawfile 'def f: $x; f'
alike --slurpfile 'def f: $x; f'
alike --rawfile '$x[0]'
alike --rawfile '$x[-1]'
alike --rawfile '$x[]'
alike --rawfile '$x[]?'
alike --rawfile '$x[0]?'
alike --rawfile '$x[-2]?'
alike --rawfile '$x[] | length'
alike --rawfile '$x[0] | length'
alike --rawfile '$x[][0] | length'
alike --rawfile '$x[0][-1] | length'
alike --rawfile '$x[][0][1] | length'
alike --slurpfile '$x[][0][1][2] | length'
alike --slurpfile '$x[][0][1] | length?'
alike --slurpfile '$x[][1-1][0] | length'
alike --slurpfile '$x[0][0][$x[1]] | length'
alike --slurpfile '$x[][0][-1.5] | length'
alike --slurpfile '$x[][536870912][0] | length'
alike --slurpfile '$x[0][0][-536870912]? | length'
alike --slurpfile '$x[][0][] | length'
alike --slurpfile '$x[][0][1:2] | length'
alike --slurpfile '$x[][] | length'
alike --slurpfile '$x[][1:2] | length'
alike --slurpfile '$x[][1-1] | length'
alike --slurpfile '$x[0][$x[1]] | length'
alike --slurpfile '$x[][1.5] | length'
alike --slurpfile '$x[][536870912] | length'
alike --slurpfile '$x[0][-536870912]? | length'
alike --slurpfile '$x[][0] | length?'
alike --slurpfile '$x[536870912] | length'
alike --slurpfile '$x[-536870912]? | length'
alike --slurpfile '$x[1.5] | length'
alike --slurpfile '$x[1-1] | length'
alike --slurpfile '$x[] | length?'
alike --slurpfile '$x[0] | length | length'
alike --slurpfile '$x[] | type'
alike --slurpfile '$x[536870912]'
alike --slurpfile '$x[-536870912]'
alike --slurpfile '$x[1.5]'
alike --slurpfile '$x[-2.5]'
alike --slurpfile '$x[-(1+1)]'
alike --slurpfile '$x[1-1]'
alike --rawfile '$x[0].id'
alike --rawfile '$x[].id'
alike --rawfile '$x[].user.id.name'
alike --slurpfile '$x[].user.id.name.first'
alike --slurpfile '$x[].user.id[0]'
alike --slurpfile '$x[1-1].user.id.name'
alike --slurpfile '$x[536870912].user.id.name'
alike --rawfile '$x[].id | length'
alike --rawfile '$x[].id[0] | length'
alike --rawfile '$x[][0].id | length'
alike --slurpfile '$x[][0].id.name | length'
alike --slurpfile '$x[][0].id | length?'
alike --slurpfile '$x[][1-1].id | length'
alike --slurpfile '$x[0][$x[1]].id | length'
alike --slurpfile '$x[][1.5].id | length'
alike --slurpfile '$x[][536870912].id | length'
alike --slurpfile '$x[0][-536870912]?.id? | length'
alike --slurpfile '$x[][].id | length'
alike --slurpfile '$x[][1:2].id | length'
alike --slurpfile '$x[536870912].id | length'
alike --slurpfile '$x[1-1].id | length'
alike --slurpfile '$x[].id | length?'
alike --slurpfile '$x[].id | type'
alike --slurpfile '$x[0].user.id.name | length'
alike --rawfile '$x[0].id?'
alike --rawfile '$x[].id?'
alike --rawfile '$x[]?.id'
alike --rawfile '$x[]?.user.id?'
alike --rawfile '$x[].user?.id | length'
alike --slurpfile '$x[].user.id.name | length'
alike --slurpfile '$x[].user.id | length?'
alike --slurpfile '$x[].user.id | type'
alike --slurpfile '$x[].user[0].id | length'
alike --slurpfile '$x[].user[0] | length?'
alike --slurpfile '$x[].user[1-1] | length'
alike --slurpfile '$x[].user[$x[0]] | length'
alike --slurpfile '$x[].user[1.5] | length'
alike --slurpfile '$x[].user[536870912] | length'
alike --slurpfile '$x[0].user[-536870912]? | length'
alike --slurpfile '$x[].user[] | length'
alike --slurpfile '$x[].user[1:2] | length'
alike --rawfile '$x[0][-1]?.id? | length'
alike --slurpfile '$x[1-1].user.id | length'
alike --slurpfile '$x[536870912].user.id | length'
alike --slurpfile '$x[].user["i"+"d"] | length'
alike --slurpfile '$x[]["u\nser"].id | length'
alike --slurpfile '$x[]?.user?.id?.name?.first?'
alike --rawfile '$x[]["a-b"]?'
alike --rawfile '$x[]["a-b"]'
alike --slurpfile '$x[]["a" + "-b"].id.name'
alike --slurpfile '$x[]["a\nb"].id.name'
alike --slurpfile '$x[]["a" + "-b"]'
alike --slurpfile '$x[]["a\"b"]'
alike --slurpfile '$x[]["a-b"]?[$x[0]]'
alike --slurpfile '$x[]["a" + "-b"]?'
alike --slurpfile '$x[]["a\"b"]?'
alike --slurpfile '$x[]["a\/b"]?'
alike --rawfile '$x[0].files?[0]'
alike --rawfile '$x[][0]'
alike --rawfile '$x[0][-1]'
alike --slurpfile '$x[][]'
alike --rawfile '$x[][0].id'
alike --slurpfile '$x[][].id'
alike --slurpfile '$x[][0].id.name'
alike --rawfile '$x[][0][1]'
alike --slurpfile '$x[][0][1].id'
alike --slurpfile '$x[][0][1][2]'
alike --slurpfile '$x[][0][]'
alike --slurpfile '$x[][0][1:2]'
alike --slurpfile '$x[][0][$x[1]]'
alike --slurpfile '$x[][1-1][0]'
alike --slurpfile '$x[][0][1.5]'
alike --slurpfile '$x[][536870912][0]'
alike --slurpfile '$x[][0][-536870912]?'
alike --slurpfile '$x[][1-1].id'
alike --slurpfile '$x[0][$x[1]].id'
alike --slurpfile '$x[][1.5].id'
alike --slurpfile '$x[][536870912].id'
alike --slurpfile '$x[0][-536870912]?.name?'
alike --rawfile '$x[0][0][0]'
alike --slurpfile '$x[][1:2]'
alike --slurpfile '$x[][1-1]'
alike --slurpfile '$x[0][-1.5]?'
alike --slurpfile '$x[][536870912]'
alike --slurpfile '$x[0][-536870912]?'
alike --slurpfile '$x[].files[]'
alike --slurpfile '$x[].files[0].id'
alike --slurpfile '$x[0].user.files[0]'
alike --slurpfile '$x[].files[$x[0]]'
alike --slurpfile '$x[0].files[1-1]'
alike --slurpfile '$x[].files[1.5]'
alike --slurpfile '$x[].files[536870912]'
alike --slurpfile '$x[0].files[-536870912]?'
alike --rawfile '$x[0]?.id?'
alike --rawfile '$x[]?.id?'
alike --rawfile '$x[0]?.user?.id'
alike --slurpfile '$x[1-1]?.id'
alike --slurpfile '$x[-536870912]?.id?'
alike --rawfile '$x[0]["a-b"]?'
alike --slurpfile '$x[0][$x[1]]?'
alike --slurpfile '$x[0]["a\(.b)"]?'
alike --slurpfile '$x[0]["a\nb"]?'
alike --slurpfile '$x[1-1].id?'
alike --rawfile '$x[-1]?.id'
alike --rawfile '$x[0]["a-b"]'
alike --rawfile '$x[]?["a-b"]'
alike --rawfile '$x[]?["a-b"] | length'
alike --slurpfile '$x[]["a" + "-b"] | length'
alike --slurpfile '$x[]["a\nb"] | length'
alike --slurpfile '$x[0]["a-b"]["i\"d"]'
alike --slurpfile '$x[0]["a\"b"]'
alike --slurpfile '$x[0]["a" + "-b"]'
alike --slurpfile '$x[1-1].id'
alike --slurpfile '$x[-536870912].id'
alike --slurpfile '$x[536870912].id'
alike --slurpfile '$x[536870912]?'
alike --slurpfile '$x[-536870912]?'
alike --slurpfile '$x[1-1]?'
alike --rawfile '$x | split(" ") | map(tonumber? // "none")'
alike --slurpfile '[$x[] | . * 2] | add'
alike --slurpfile 'reduce $x[] as $n (0; . + $n) | error'
alike --slurpfile '$x[0] |= error'
alike --slurpfile '$nothing'
alike --slurpfile '$x['

# Two pipes, and one beside a file and an input.
for bin in "$old" "$new"; do
    native --slurpfile x <(cat "$d/data") --rawfile y <(cat "$d/data") '$x, $y' > "$d/two.$(basename "$(dirname "$bin")")"
    printf '7 8\n' | timeout 5 bash -c 'exec -a jq "$@"' _ "$bin" -c --slurpfile x <(cat "$d/data") --slurpfile y "$d/data" '[., $x, $y]' >> "$d/two.$(basename "$(dirname "$bin")")"
done
cmp "$d"/two.*
