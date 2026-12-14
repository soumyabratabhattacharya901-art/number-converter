import streamlit as st

def is_valid(s, base_name):
    if s == "":
        return False, "Empty input is not allowed!"
    if s[0] == '-':
        s = s[1:]
    if s == "" or s == ".":
        return False, "Please enter a valid number!"
    if s.count('.') > 1:
        return False, "A number cannot have 2 decimal points!"

    allowed = ""
    if base_name == "Decimal":
        allowed = "0123456789."
    elif base_name == "Binary":
        allowed = "01."
    elif base_name == "Octal":
        allowed = "01234567."
    elif base_name == "Hexa":
        allowed = "0123456789ABCDEFabcdef."

    for ch in s:
        if ch not in allowed:
            if base_name == "Binary":
                return False, f"Binary allows only 0 and 1! You entered {ch}"
            elif base_name == "Octal":
                return False, f"Octal allows only 0 to 7! You entered {ch}"
            elif base_name == "Hexa":
                return False, f"Hexa allows only 0-9 and A-F! You entered {ch}"
            else:
                return False, f"Decimal allows only 0-9! You entered {ch}"
    return True, ""

def convert_logic(input_num, base_name, bits):
    # Same logic as console code
    is_negative = False
    temp = input_num
    if temp[0] == '-':
        is_negative = True
        temp = temp[1:]

    if '.' in temp:
        int_str, frac_str = temp.split('.')
    else:
        int_str, frac_str = temp, ""

    if int_str == "":
        int_str = "0"

    base = {"Decimal": 10, "Binary": 2, "Octal": 8, "Hexa": 16}[base_name]
    hex_chars = "0123456789ABCDEF"

    int_part = 0
    temp_p = 1
    for i in range(len(int_str)-1, -1, -1):
        v = hex_chars.index(int_str[i].upper())
        int_part += v * temp_p
        temp_p *= base

    frac_part = 0.0
    p = 1.0 / base
    for ch in frac_str:
        v = hex_chars.index(ch.upper())
        frac_part += v * p
        p /= base

    float_val = int_part + frac_part
    if is_negative:
        float_val = -float_val

    # Binary
    n = int_part
    bin_val = "0" if n == 0 else ""
    if n != 0:
        t = ""
        while n > 0:
            t = str(n % 2) + t
            n //= 2
        bin_val = t

    f = frac_part
    bin_frac = ""
    c = 0
    while f > 0 and c < 10:
        f *= 2
        if f >= 1:
            bin_frac += "1"
            f -= 1
        else:
            bin_frac += "0"
        c += 1

    # Octal
    n = int_part
    oct_val = "0" if n == 0 else ""
    if n != 0:
        t = ""
        while n > 0:
            t = str(n % 8) + t
            n //= 8
        oct_val = t
    f = frac_part
    oct_frac = ""
    c = 0
    while f > 0 and c < 10:
        f *= 8
        d = int(f)
        oct_frac += str(d)
        f -= d
        c += 1

    # Hexa
    n = int_part
    hex_val = "0" if n == 0 else ""
    if n != 0:
        t = ""
        while n > 0:
            t = hex_chars[n % 16] + t
            n //= 16
        hex_val = t
    f = frac_part
    hex_frac = ""
    c = 0
    while f > 0 and c < 10:
        f *= 16
        d = int(f)
        hex_frac += hex_chars[d]
        f -= d
        c += 1

    # Overflow Check - Same as before
    if len(bin_val) > bits:
        return None, f"Overflow! {bin_val} cannot fit in {bits} bits! Please use larger bits."

    # Complement
    fixed = bin_val
    while len(fixed) < bits:
        fixed = "0" + fixed

    ones_val = "".join("1" if ch == "0" else "0" for ch in fixed)
    twos_val = ""
    carry = 1
    for i in range(len(ones_val)-1, -1, -1):
        if ones_val[i] == '1' and carry == 1:
            twos_val = '0' + twos_val
            carry = 1
        elif ones_val[i] == '0' and carry == 1:
            twos_val = '1' + twos_val
            carry = 0
        else:
            twos_val = ones_val[i] + twos_val

    # BCD
    table = ["0000","0001","0010","0011","0100","0101","0110","0111","1000","1001"]
    bcd_val = " ".join(table[ord(ch)-48] for ch in str(int_part))

    # Gray
    orig = bin_val.lstrip("0") or "0"
    gray_val = orig[0]
    for i in range(1, len(orig)):
        gray_val += "0" if orig[i] == orig[i-1] else "1"

    # IEEE 754
    if int_part == 0 and frac_part == 0:
        ieee_val = ("1" if is_negative else "0") + " | 00000000 | 00000000000000000000000"
    else:
        sign = "1" if is_negative else "0"
        clean_bin = bin_val.lstrip("0") or "0"
        full_bin = clean_bin + bin_frac
        first_one = full_bin.index("1")
        if int_part >= 1:
            exp_val = len(clean_bin) - 1
        else:
            exp_val = -(first_one + 1)
        mantissa = (full_bin[first_one+1:] + "0"*23)[:23]
        exp_n = 127 + exp_val
        exp_bin = ""
        while exp_n > 0:
            exp_bin = str(exp_n % 2) + exp_bin
            exp_n //= 2
        exp_bin = exp_bin.rjust(8, "0")
        ieee_val = sign + " | " + exp_bin + " | " + mantissa

    bin_out = bin_val + ("." + bin_frac if bin_frac else "")
    oct_out = oct_val + ("." + oct_frac if oct_frac else "")
    hex_out = hex_val + ("." + hex_frac if hex_frac else "")
    if is_negative:
        bin_out = "-" + bin_out
        oct_out = "-" + oct_out
        hex_out = "-" + hex_out

    result = f"""Decimal : {float_val}
Binary  : {bin_out}
Octal   : {oct_out}
Hexa    : {hex_out}

1's Complement : {ones_val}
2's Complement : {twos_val}
BCD  : {bcd_val}
Gray : {gray_val}

IEEE 754 : {ieee_val}
Means -> Sign | Exponent | Mantissa
"""
    return result, ""

# ---------------- MAIN - Pure Python Streamlit, No HTML ---------------- #

st.title("NUMBER CONVERTER")
st.write("Decimal | Binary | Octal | Hexa | Complement | BCD | Gray | IEEE 754")

input_num = st.text_input("Enter Number:", "42.5")
base_name = st.selectbox("Number Base:", ["Decimal", "Binary", "Octal", "Hexa"])
bits = st.selectbox("Bits:", [4, 8, 16, 32], index=1)

if st.button("CONVERT"):
    valid, err = is_valid(input_num.strip(), base_name)
    if not valid:
        st.error("Error : " + err)
    else:
        result, err2 = convert_logic(input_num.strip(), base_name, bits)
        if err2 != "":
            st.error("Error : " + err2)
        else:
            st.subheader("RESULT - All to All Conversion")
            st.code(result)

if st.button("CLEAR"):
    st.rerun()