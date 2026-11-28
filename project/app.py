import csv
import random
import time
import gradio as gr
import pandas as pd


# ---------------------------------------------------------
# Function 1: Simulate Live 8-Channel ESP32 Sensor Data
# ---------------------------------------------------------
def simulate_sensor_data(num_samples):
    data = []
    for _ in range(int(num_samples)):
        timestamp = time.strftime('%H:%M:%S')
        # 8 Analog Pressure Sensor Values (Range: 100 - 900)
        sensors = [random.randint(100, 900) for _ in range(8)]
        
        row = {'Timestamp': timestamp}
        for i, val in enumerate(sensors, 1):
            row[f'Sensor Value{i}'] = val
        data.append(row)
        time.sleep(0.05)
        
    df = pd.DataFrame(data)
    
    # Save to local CSV for download
    output_filepath = "pressure_sensor_data.csv"
    df.to_csv(output_filepath, index=False)
    
    # Reshape DataFrame for LinePlot (Long format)
    df_melted = df.melt(id_vars=["Timestamp"], var_name="Sensor", value_name="Pressure Value")
    
    return df, df_melted, output_filepath

# ---------------------------------------------------------
# Function 2: Process Uploaded CSV File
# ---------------------------------------------------------
def process_uploaded_csv(file_obj):
    if file_obj is None:
        return None, None
    df = pd.read_csv(file_obj.name)
    if 'Timestamp' in df.columns:
        df_melted = df.melt(id_vars=["Timestamp"], var_name="Sensor", value_name="Pressure Value")
    else:
        df_melted = df
    return df, df_melted

# ---------------------------------------------------------
# Gradio Dashboard UI Setup
# ---------------------------------------------------------
with gr.Blocks(title="ESP32 Pressure Sensor Acquisition System") as demo:
    gr.Markdown(
        """
        # 📊 ESP32 8-Channel Pressure Data Acquisition System
        ### Real-Time Sensor Data Simulation, Visualization & Data Analytics Interface
        """
    )
    
    with gr.Tab("⚡ Live Acquisition Simulation"):
        with gr.Row():
            with gr.Column(scale=1):
                samples_input = gr.Slider(
                    minimum=10, 
                    maximum=200, 
                    value=50, 
                    step=10, 
                    label="Number of Data Samples to Acquire"
                )
                start_btn = gr.Button("🚀 Start Data Acquisition", variant="primary")
                csv_download = gr.File(label="📥 Download Acquired CSV Data")
                
            with gr.Column(scale=2):
                live_plot = gr.LinePlot(
                    x="Timestamp",
                    y="Pressure Value",
                    color="Sensor",
                    title="8-Channel Pressure Real-Time Waveform"
                )
        
        table_output = gr.Dataframe(label="Acquired Sensor Data Table", interactive=False)
        
        start_btn.click(
            fn=simulate_sensor_data,
            inputs=[samples_input],
            outputs=[table_output, live_plot, csv_download]
        )

    with gr.Tab("📁 Upload & Analyze Existing CSV"):
        file_input = gr.File(label="Upload Pressure Sensor CSV File", file_types=[".csv"])
        upload_btn = gr.Button("Analyze Data", variant="secondary")
        
        with gr.Row():
            uploaded_table = gr.Dataframe(label="Uploaded Dataset Preview")
            uploaded_plot = gr.LinePlot(
                x="Timestamp",
                y="Pressure Value",
                color="Sensor",
                title="Sensor Trends"
            )
            
        upload_btn.click(
            fn=process_uploaded_csv,
            inputs=[file_input],
            outputs=[uploaded_table, uploaded_plot]
        )

# Launch App
if __name__ == "__main__":
    demo.launch()