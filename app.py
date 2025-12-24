import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Agitator Design Calculator", layout="wide")

st.title("🏭 Agitator Design & GA Drawing Tool")
st.markdown("""
This tool calculates agitator parameters and generates a **live parametric drawing** (replacing the Excel Camera Tool).
""")

# --- SIDEBAR: INPUTS (Replaces your INPUTS sheet) ---
st.sidebar.header("1. Process Data")
density = st.sidebar.number_input("Density (kg/m3)", value=1000.0)
viscosity = st.sidebar.number_input("Viscosity (cP)", value=1.0)
pressure = st.sidebar.number_input("Design Pressure (kg/cm2)", value=5.0)

st.sidebar.header("2. Tank Geometry")
tank_dia = st.sidebar.number_input("Tank Diameter (mm)", value=2000.0)
tank_height = st.sidebar.number_input("Tank Height (mm)", value=3000.0)
head_type = st.sidebar.selectbox("Head Type", ["Torispherical", "Flat", "Ellipsoidal"])

st.sidebar.header("3. Agitator Specs")
motor_power = st.sidebar.number_input("Motor Power (kW)", value=5.5)
motor_rpm = st.sidebar.number_input("Motor RPM", value=1440.0)
gearbox_ratio = st.sidebar.number_input("Gearbox Ratio", value=15.0)
shaft_len = st.sidebar.number_input("Shaft Length (mm)", value=2500.0)
impeller_dia = st.sidebar.number_input("Impeller Diameter (mm)", value=800.0)
impeller_type = st.sidebar.selectbox("Impeller Type", ["Pitch Blade Turbine", "Hydrofoil", "Anchor"])

# --- CALCULATIONS (Replaces your CALCULATION sheet) ---
# Note: These are standard engineering formulas. You can tweak them to match your Excel exactly.
output_rpm = motor_rpm / gearbox_ratio
torque_nm = (9550 * motor_power) / output_rpm if output_rpm > 0 else 0
# Basic shaft diameter estimation based on torque (simplified shear stress theory)
shear_stress_allowable = 40 # N/mm2 (Example for SS316)
req_shaft_dia_torsion = ((16 * torque_nm * 1000) / (np.pi * shear_stress_allowable))**(1/3)

# --- DISPLAY OUTPUTS ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📊 Design Outputs")
    st.metric("Output Speed (RPM)", f"{output_rpm:.2f}")
    st.metric("Rated Torque (Nm)", f"{torque_nm:.2f}")
    st.metric("Min. Shaft Dia (Torsion)", f"{req_shaft_dia_torsion:.2f} mm")
    
    st.info("ℹ️ This calculates the theoretical minimum shaft diameter based on Torsion only. Update logic for Bending Moment as needed.")

# --- THE "CAMERA TOOL" REPLACEMENT (Dynamic Drawing) ---
with col2:
    st.subheader("📐 Live GA Drawing")
    
    # Create a figure
    fig, ax = plt.subplots(figsize=(8, 8))
    
    # Define Scale (pixels per mm roughly) to fit in plot
    # We normalize everything to the Tank Height for easier plotting
    
    # 1. Draw Tank Shell
    tank_radius = tank_dia / 2
    tank_rect = patches.Rectangle((-tank_radius, 0), tank_dia, tank_height, 
                                  linewidth=2, edgecolor='#333333', facecolor='none', label='Tank')
    ax.add_patch(tank_rect)
    
    # 2. Draw Liquid Level (Assumed 80% for visual)
    liquid_h = tank_height * 0.8
    liquid_rect = patches.Rectangle((-tank_radius, 0), tank_dia, liquid_h, 
                                    linewidth=0, facecolor='#e0f7fa', alpha=0.5, label='Liquid')
    ax.add_patch(liquid_rect)
    
    # 3. Draw Agitator Shaft
    # Shaft starts from top of tank and goes down
    shaft_width = max(req_shaft_dia_torsion, 50) # Use calculated dia, min 50 for visibility
    shaft_x = -shaft_width / 2
    shaft_y_start = tank_height + 300 # Motor mount height
    shaft_rect = patches.Rectangle((shaft_x, tank_height - shaft_len), shaft_width, shaft_len + 300, 
                                   linewidth=1, edgecolor='black', facecolor='gray')
    ax.add_patch(shaft_rect)
    
    # 4. Draw Impeller
    imp_y = tank_height - shaft_len + 50 # Slightly above shaft tip
    imp_radius = impeller_dia / 2
    
    if impeller_type == "Anchor":
        # Draw Anchor shape (U-shape)
        # Left arm
        ax.add_patch(patches.Rectangle((-imp_radius, imp_y), 20, imp_radius, color='red'))
        # Right arm
        ax.add_patch(patches.Rectangle((imp_radius - 20, imp_y), 20, imp_radius, color='red'))
        # Bottom bar
        ax.add_patch(patches.Rectangle((-imp_radius, imp_y), impeller_dia, 20, color='red'))
        
    else:
        # Draw Standard Blade (Rectangle)
        blade_h = impeller_dia * 0.2 # Aspect ratio
        imp_rect = patches.Rectangle((-imp_radius, imp_y), impeller_dia, blade_h, 
                                     linewidth=1, edgecolor='black', facecolor='red')
        ax.add_patch(imp_rect)

    # 5. Draw Motor/Gearbox
    motor_w = tank_dia * 0.25
    motor_h = tank_height * 0.15
    motor_y = shaft_y_start
    motor_rect = patches.Rectangle((-motor_w/2, motor_y), motor_w, motor_h, 
                                   linewidth=1, edgecolor='black', facecolor='#2c3e50')
    ax.add_patch(motor_rect)
    ax.text(0, motor_y + motor_h/2, "MOTOR", ha='center', va='center', color='white', fontweight='bold')

    # Formatting Plot
    ax.set_xlim(-tank_radius * 1.5, tank_radius * 1.5)
    ax.set_ylim(-100, tank_height * 1.3)
    ax.set_aspect('equal')
    ax.axis('off') # Hide graph axes to look like a drawing
    
    st.pyplot(fig)

# --- EXPORT DATA BUTTON ---
st.download_button(
    label="Download Design Datasheet (CSV)",
    data=f"Tank Dia,{tank_dia}\nMotor Power,{motor_power}\nTorque,{torque_nm}",
    file_name="agitator_design.csv",
    mime="text/csv"
)
