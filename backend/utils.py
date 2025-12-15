import re

def sanitize_latex(text: str) -> str:
    """
    Escapes reserved LaTeX characters to prevent compilation errors.
    """
    if not text:
        return ""
        
    # Map of dangerous characters
    replacements = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
        '\\': r'\textbackslash{}',
    }
    
    # Efficient regex-based replacement
    pattern = re.compile('|'.join(re.escape(key) for key in replacements.keys()))
    return pattern.sub(lambda x: replacements[x.group()], text)