import streamlit as st
import math
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from scipy import integrate, optimize
from sympy import symbols, diff, integrate as sympy_integrate, lambdify
import re

# Page config
st.set_page_config(
    page_title="Advanced Scientific Calculator",
    page_icon="🧮",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .result-box {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .history-item {
        padding: 0.5rem;
        margin: 0.2rem 0;
        background-color: #f8f9fa;
        border-radius: 5px;
        border-left: 3px solid #6c757d;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state for history and memory
if 'calculation_history' not in st.session_state:
    st.session_state.calculation_history = []
if 'memory' not in st.session_state:
    st.session_state.memory = 0
if 'previous_results' not in st.session_state:
    st.session_state.previous_results = {}

# Constants database
CONSTANTS = {
    "π (Pi)": math.pi,
    "e (Euler)": math.e,
    "c (Speed of Light)": 299792458,
    "G (Gravitational)": 6.67430e-11,
    "h (Planck)": 6.62607015e-34,
    "k (Boltzmann)": 1.380649e-23,
    "NA (Avogadro)": 6.02214076e23,
    "R (Gas)": 8.314462618,
    "g (Gravity)": 9.80665
}

# Unit conversion factors
UNIT_CONVERSIONS = {
    "Length": {
        "meters": 1, "kilometers": 1000, "centimeters": 0.01, 
        "millimeters": 0.001, "miles": 1609.34, "feet": 0.3048,
        "inches": 0.0254, "yards": 0.9144
    },
    "Mass": {
        "kilograms": 1, "grams": 0.001, "milligrams": 1e-6,
        "pounds": 0.453592, "ounces": 0.0283495
    },
    "Temperature": {
        "celsius": ("C", lambda x: x, lambda x: x),
        "fahrenheit": ("F", lambda x: (x - 32) * 5/9, lambda x: x * 9/5 + 32),
        "kelvin": ("K", lambda x: x - 273.15, lambda x: x + 273.15)
    }
}

# Main header
st.markdown('<div class="main-header">🧮 Advanced Scientific Calculator</div>', unsafe_allow_html=True)
st.markdown("**Professional calculator with scientific, engineering, calculus, statistics, and graphing capabilities**")

# Create tabs for different calculator modes
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🔢 Basic Calculator", 
    "🧪 Scientific", 
    "📈 Calculus", 
    "🧮 Matrices", 
    "📊 Statistics", 
    "📐 Unit Converter", 
    "📋 History & Settings"
])

with tab1:
    st.markdown('<div class="section-header">Basic Operations</div>', unsafe_allow_html=True)
    
    # Expression input with support for advanced operations
    expression = st.text_input("Enter expression (supports +, -, *, /, ^, (, ), sin, cos, tan, log, ln, sqrt, etc.):", 
                              value="", placeholder="e.g., 2 + 3 * (4 - 1) or sin(45)")
    
    if st.button("Evaluate Expression", type="primary"):
        if expression:
            try:
                # Enhanced evaluation function
                def safe_eval(expr):
                    # Replace symbols and functions
                    expr = expr.replace('^', '**')
                    expr = expr.replace('π', 'math.pi')
                    expr = expr.replace('e', 'math.e')
                    
                    # Handle trigonometric functions (assuming degrees)
                    for func in ['sin', 'cos', 'tan']:
                        expr = re.sub(fr'{func}\(([^)]+)\)', 
                                    fr'math.{func}(math.radians(\1))', expr)
                    
                    # Handle other functions
                    expr = re.sub(r'ln\(([^)]+)\)', r'math.log(\1)', expr)
                    expr = re.sub(r'log\(([^)]+)\)', r'math.log10(\1)', expr)
                    expr = re.sub(r'sqrt\(([^)]+)\)', r'math.sqrt(\1)', expr)
                    expr = re.sub(r'exp\(([^)]+)\)', r'math.exp(\1)', expr)
                    
                    # Evaluate safely
                    allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith('_')}
                    allowed_names.update({'math': math})
                    return eval(expr, {"__builtins__": {}}, allowed_names)
                
                result = safe_eval(expression)
                
                # Format result based on magnitude
                if abs(result) > 1e6 or (abs(result) < 1e-6 and result != 0):
                    result_str = f"{result:.6e}"
                else:
                    result_str = f"{result:.10g}"
                
                st.markdown(f'<div class="result-box">**Result:** {result_str}</div>', unsafe_allow_html=True)
                
                # Add to history
                st.session_state.calculation_history.insert(0, f"{expression} = {result_str}")
                st.session_state.previous_results['last_result'] = result
                
            except Exception as e:
                st.error(f"Error evaluating expression: {e}")

with tab2:
    st.markdown('<div class="section-header">Scientific Functions</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Trigonometric")
        trig_num = st.number_input("Angle (degrees)", value=45.0, key="trig_num")
        
        if st.button("Calculate Trig Functions"):
            rad = math.radians(trig_num)
            results = {
                "sin": math.sin(rad),
                "cos": math.cos(rad),
                "tan": math.tan(rad),
                "asin": math.degrees(math.asin(math.sin(rad))),
                "acos": math.degrees(math.acos(math.cos(rad))),
                "atan": math.degrees(math.atan(math.tan(rad)))
            }
            
            for func, val in results.items():
                st.write(f"{func}({trig_num}°) = {val:.6f}")
    
    with col2:
        st.subheader("Logarithmic & Exponential")
        log_num = st.number_input("Value", value=10.0, key="log_num", min_value=1e-10)
        
        if st.button("Calculate Log/Exp"):
            results = {
                "log₁₀": math.log10(log_num),
                "ln": math.log(log_num),
                "eˣ": math.exp(log_num),
                "2ˣ": 2**log_num
            }
            
            for func, val in results.items():
                st.write(f"{func}({log_num}) = {val:.6f}")
    
    with col3:
        st.subheader("Advanced Functions")
        adv_num = st.number_input("Value", value=2.0, key="adv_num")
        
        if st.button("Calculate Advanced"):
            results = {
                "√x": math.sqrt(adv_num),
                "x²": adv_num**2,
                "x³": adv_num**3,
                "|x|": abs(adv_num),
                "Γ(x)": math.gamma(adv_num) if adv_num > 0 else "Undefined"
            }
            
            for func, val in results.items():
                st.write(f"{func}({adv_num}) = {val}")

with tab3:
    st.markdown('<div class="section-header">Calculus Operations</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Differentiation")
        diff_expr = st.text_input("f(x) =", value="x**2", placeholder="e.g., x**2 + 3*x + 1")
        diff_point = st.number_input("Evaluate at x =", value=2.0)
        
        if st.button("Differentiate"):
            try:
                x = symbols('x')
                expr = sympy_integrate.sympify(diff_expr)
                derivative = diff(expr, x)
                f_prime = lambdify(x, derivative)
                result = f_prime(diff_point)
                
                st.markdown(f'<div class="result-box">**f\'(x) =** {derivative}<br>**f\'({diff_point}) =** {result:.6f}</div>', 
                           unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        st.subheader("Integration")
        int_expr = st.text_input("f(x) =", value="x**2", placeholder="e.g., x**2 + 3*x + 1", key="int_expr")
        int_lower = st.number_input("Lower limit", value=0.0)
        int_upper = st.number_input("Upper limit", value=1.0)
        
        if st.button("Integrate"):
            try:
                def f(x):
                    return eval(int_expr.replace('x', str(x)))
                
                result, error = integrate.quad(f, int_lower, int_upper)
                st.markdown(f'<div class="result-box">**∫({int_expr})dx from {int_lower} to {int_upper} =** {result:.6f}</div>', 
                           unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {e}")

with tab4:
    st.markdown('<div class="section-header">Matrix Operations</div>', unsafe_allow_html=True)
    
    matrix_size = st.selectbox("Matrix Size", ["2x2", "3x3", "Custom"])
    
    if matrix_size == "2x2":
        st.write("Enter matrix A:")
        col1, col2 = st.columns(2)
        with col1:
            a11 = st.number_input("A[1,1]", value=1.0, key="a11")
            a21 = st.number_input("A[2,1]", value=3.0, key="a21")
        with col2:
            a12 = st.number_input("A[1,2]", value=2.0, key="a12")
            a22 = st.number_input("A[2,2]", value=4.0, key="a22")
        
        A = np.array([[a11, a12], [a21, a22]])
        
    elif matrix_size == "3x3":
        st.write("Enter matrix A:")
        col1, col2, col3 = st.columns(3)
        with col1:
            a11 = st.number_input("A[1,1]", value=1.0, key="a11_3")
            a21 = st.number_input("A[2,1]", value=4.0, key="a21_3")
            a31 = st.number_input("A[3,1]", value=7.0, key="a31_3")
        with col2:
            a12 = st.number_input("A[1,2]", value=2.0, key="a12_3")
            a22 = st.number_input("A[2,2]", value=5.0, key="a22_3")
            a32 = st.number_input("A[3,2]", value=8.0, key="a32_3")
        with col3:
            a13 = st.number_input("A[1,3]", value=3.0, key="a13_3")
            a23 = st.number_input("A[2,3]", value=6.0, key="a23_3")
            a33 = st.number_input("A[3,3]", value=9.0, key="a33_3")
        
        A = np.array([[a11, a12, a13], [a21, a22, a23], [a31, a32, a33]])
    
    if st.button("Calculate Matrix Properties"):
        try:
            det = np.linalg.det(A)
            rank = np.linalg.matrix_rank(A)
            trace = np.trace(A)
            
            st.markdown(f'<div class="result-box">'
                       f'**Determinant:** {det:.6f}<br>'
                       f'**Rank:** {rank}<br>'
                       f'**Trace:** {trace:.6f}'
                       f'</div>', unsafe_allow_html=True)
            
            if det != 0:
                inv_A = np.linalg.inv(A)
                st.write("**Inverse:**")
                st.dataframe(pd.DataFrame(inv_A))
        except Exception as e:
            st.error(f"Error: {e}")

with tab5:
    st.markdown('<div class="section-header">Statistical Analysis</div>', unsafe_allow_html=True)
    
    data_input = st.text_area("Enter data (comma or space separated):", value="1, 2, 3, 4, 5, 6, 7, 8, 9, 10")
    
    if st.button("Calculate Statistics"):
        try:
            # Parse input data
            data = [float(x.strip()) for x in re.split(r'[,\s]+', data_input) if x.strip()]
            
            if data:
                stats = {
                    "Count": len(data),
                    "Mean": np.mean(data),
                    "Median": np.median(data),
                    "Std Dev": np.std(data),
                    "Variance": np.var(data),
                    "Min": min(data),
                    "Max": max(data),
                    "Sum": sum(data)
                }
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                for stat, value in stats.items():
                    st.write(f"**{stat}:** {value:.6f}")
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Create histogram
                fig, ax = plt.subplots()
                ax.hist(data, bins=min(10, len(data)), alpha=0.7, edgecolor='black')
                ax.set_xlabel('Values')
                ax.set_ylabel('Frequency')
                ax.set_title('Data Distribution')
                st.pyplot(fig)
        except Exception as e:
            st.error(f"Error processing data: {e}")

with tab6:
    st.markdown('<div class="section-header">Unit Converter</div>', unsafe_allow_html=True)
    
    conv_type = st.selectbox("Conversion Type", list(UNIT_CONVERSIONS.keys()))
    col1, col2, col3 = st.columns(3)
    
    with col1:
        from_unit = st.selectbox("From", list(UNIT_CONVERSIONS[conv_type].keys()))
    with col2:
        value = st.number_input("Value", value=1.0)
    with col3:
        to_unit = st.selectbox("To", list(UNIT_CONVERSIONS[conv_type].keys()))
    
    if st.button("Convert"):
        if conv_type == "Temperature":
            # Special handling for temperature
            temp_type, to_base, from_base = UNIT_CONVERSIONS[conv_type][from_unit]
            base_value = to_base(value)
            result = from_base(base_value)
            st.success(f"{value}°{temp_type} = {result:.2f}°{UNIT_CONVERSIONS[conv_type][to_unit][0]}")
        else:
            # Standard unit conversion
            base_value = value * UNIT_CONVERSIONS[conv_type][from_unit]
            result = base_value / UNIT_CONVERSIONS[conv_type][to_unit]
            st.success(f"{value} {from_unit} = {result:.6f} {to_unit}")

with tab7:
    st.markdown('<div class="section-header">History & Memory</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Calculation History")
        if st.session_state.calculation_history:
            for i, calc in enumerate(st.session_state.calculation_history[:10]):  # Show last 10
                st.markdown(f'<div class="history-item">{calc}</div>', unsafe_allow_html=True)
            
            if st.button("Clear History"):
                st.session_state.calculation_history = []
                st.rerun()
        else:
            st.info("No calculations yet")
    
    with col2:
        st.subheader("Memory Functions")
        current_memory = st.session_state.memory
        st.write(f"Current Memory: {current_memory}")
        
        mem_col1, mem_col2, mem_col3, mem_col4 = st.columns(4)
        
        with mem_col1:
            if st.button("MS (Memory Store)"):
                if 'last_result' in st.session_state.previous_results:
                    st.session_state.memory = st.session_state.previous_results['last_result']
                    st.rerun()
        
        with mem_col2:
            if st.button("MR (Memory Recall)"):
                st.session_state.previous_results['last_result'] = st.session_state.memory
                st.info(f"Recalled: {st.session_state.memory}")
        
        with mem_col3:
            if st.button("M+ (Memory Add)"):
                if 'last_result' in st.session_state.previous_results:
                    st.session_state.memory += st.session_state.previous_results['last_result']
                    st.rerun()
        
        with mem_col4:
            if st.button("MC (Memory Clear)"):
                st.session_state.memory = 0
                st.rerun()
        
        st.subheader("Constants")
        constant = st.selectbox("Select Constant", list(CONSTANTS.keys()))
        st.write(f"{constant} = {CONSTANTS[constant]}")

# Footer
st.markdown("---")
st.markdown("**Advanced Scientific Calculator v2.0** • Built with Python, Streamlit, NumPy, SciPy, and Matplotlib")
