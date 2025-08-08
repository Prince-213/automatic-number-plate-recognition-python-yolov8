import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
from ultralytics import YOLO
import supervision as sv
import easyocr

# Set appearance mode and color theme
ctk.set_appearance_mode("System")  # "System", "Dark", or "Light"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"

class LicensePlateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("License Plate Detection System")
        self.root.geometry("1000x750")
        
        # Offender database (plate number: status)
        self.offender_db = {
            "ABC123": {"status": "Wanted", "offense": "Speeding (50km/h over limit)"},
            "413-SUA": {"status": "Suspended", "offense": "DUI"},
            "DEF456": {"status": "Stolen", "offense": "Vehicle theft"},
            "GHI789": {"status": "Expired", "offense": "Registration 2 years overdue"},
            "JKL012": {"status": "Wanted", "offense": "Hit and run"}
        }
        
        # Load model and OCR reader once
        self.model = YOLO('./license.pt')  # Replace with your model path
        self.reader = easyocr.Reader(['en'])
        
        # Current detection results
        self.current_results = []
        
        # Create welcome page first
        self.create_welcome_page()
    
    def create_welcome_page(self):
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Welcome frame
        welcome_frame = ctk.CTkFrame(self.root, corner_radius=10)
        welcome_frame.pack(pady=100, padx=100, fill="both", expand=True)
        
        # Welcome label
        ctk.CTkLabel(
            welcome_frame, 
            text="License Plate Detection System",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=40)
        
        # Description label
        ctk.CTkLabel(
            welcome_frame,
            text="This application detects license plates in images and checks them against\nan offender database using AI-powered computer vision.",
            font=ctk.CTkFont(size=14),
            wraplength=400
        ).pack(pady=10)
        
        # Start button
        ctk.CTkButton(
            welcome_frame,
            text="Get Started",
            command=self.create_main_ui,
            font=ctk.CTkFont(size=16),
            width=200,
            height=40
        ).pack(pady=30)
    
    def create_main_ui(self):
        # Clear welcome page
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configure grid layout
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        
        # Header frame
        header_frame = ctk.CTkFrame(self.root, corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="nsew")
        
        # Header label
        ctk.CTkLabel(
            header_frame,
            text="License Plate Detection",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left", padx=20, pady=10)
        
        # Main content frame
        main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        main_frame.grid(row=1, column=0, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Control panel
        control_panel = ctk.CTkFrame(main_frame, width=200, corner_radius=10)
        control_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Upload button
        self.upload_btn = ctk.CTkButton(
            control_panel,
            text="Upload Image",
            command=self.upload_image,
            font=ctk.CTkFont(size=14),
            width=180,
            height=40
        )
        self.upload_btn.pack(pady=10)
        
        # Add to database button
        self.add_btn = ctk.CTkButton(
            control_panel,
            text="Add to Database",
            command=self.add_to_database,
            font=ctk.CTkFont(size=14),
            width=180,
            height=40,
            state="disabled"
        )
        self.add_btn.pack(pady=10)
        
        # View database button
        ctk.CTkButton(
            control_panel,
            text="View Database",
            command=self.view_database,
            font=ctk.CTkFont(size=14),
            width=180,
            height=40
        ).pack(pady=10)
        
        # Image display area
        image_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        image_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=10, pady=10)
        
        self.image_label = ctk.CTkLabel(image_frame, text="")
        self.image_label.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Results frame
        results_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        results_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        ctk.CTkLabel(
            results_frame,
            text="Detection Results",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        self.results_text = ctk.CTkTextbox(
            results_frame,
            width=300,
            font=ctk.CTkFont(size=12),
            wrap="word"
        )
        self.results_text.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Configure grid weights
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=3)
        main_frame.grid_rowconfigure(1, weight=1)
    
    def upload_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png")])
        if not file_path:
            return
        
        # Process and annotate image
        result_image, detections = self.detect_and_annotate(file_path)
        
        # Store current results for possible database addition
        self.current_results = detections
        
        # Enable add button if we found plates
        self.add_btn.configure(state="normal" if detections else "disabled")
        
        # Resize for display
        result_resized = result_image.resize((700, 400))
        result_tk = ImageTk.PhotoImage(result_resized)
        
        self.image_label.configure(image=result_tk)
        self.image_label.image = result_tk
    
    def detect_and_annotate(self, image_path):
        # Load and prepare image
        image = Image.open(image_path).convert("RGB")
        result = self.model.predict(image, conf=0.25)[0]
        detections = sv.Detections.from_ultralytics(result)
        
        # Read text for each box and check against database
        labels = []
        plate_info = []
        
        for box in detections.xyxy:
            x1, y1, x2, y2 = map(int, box)
            cropped = image.crop((x1, y1, x2, y2))
            cropped_np = np.array(cropped)
            
            # OCR processing
            ocr_result = self.reader.readtext(cropped_np)
            plate_text = "NoText"
            
            if ocr_result:
                ocr_result.sort(key=lambda x: x[2], reverse=True)
                plate_text = ocr_result[0][1].strip().upper()
                
                # Check against database
                db_status = self.check_plate_status(plate_text)
                label_text = f"{plate_text} - {db_status}"
                
                # Add to results display
                plate_info.append({
                    "plate": plate_text,
                    "status": db_status,
                    "coordinates": (x1, y1, x2, y2)
                })
            else:
                label_text = "NoText - Not in database"
                
            labels.append(label_text)
        
        # Update results display
        self.update_results_display(plate_info)
        
        # Update labels in detections
        detections.data['class_name'] = labels
        
        # Annotate using Supervision
        annotated_image = image.copy()
        box_annotator = sv.BoxCornerAnnotator(color=sv.Color.GREEN)
        label_annotator = sv.LabelAnnotator(text_color=sv.Color.BLACK, color=sv.Color.GREEN)
        
        annotated_image = box_annotator.annotate(annotated_image, detections)
        annotated_image = label_annotator.annotate(annotated_image, detections)
        
        return annotated_image, plate_info
    
    def check_plate_status(self, plate_number):
        """Check plate against database and return status"""
        plate_number = plate_number.upper()
        
        if plate_number in self.offender_db:
            status = self.offender_db[plate_number]["status"]
            return f"OFFENDER ({status})"
        else:
            return "CLEAN"
    
    def update_results_display(self, plate_info):
        self.results_text.configure(state="normal")
        self.results_text.delete("1.0", "end")
        
        if not plate_info:
            self.results_text.insert("end", "No license plates detected")
        else:
            for info in plate_info:
                plate = info["plate"]
                status = info["status"]
                
                self.results_text.insert("end", f"Plate: {plate}\n")
                
                if "OFFENDER" in status:
                    self.results_text.insert("end", f"Status: {status}\n", "warning")
                    offense = self.offender_db.get(plate, {}).get("offense", "Unknown offense")
                    self.results_text.insert("end", f"Offense: {offense}\n\n", "warning")
                else:
                    self.results_text.insert("end", f"Status: {status}\n\n", "clean")
        
        self.results_text.tag_config("warning", foreground="red")
        self.results_text.tag_config("clean", foreground="green")
        self.results_text.configure(state="disabled")
    
    def add_to_database(self):
        if not self.current_results:
            messagebox.showwarning("No Plates", "No license plates detected to add to database")
            return
        
        # Create a dialog to select which plate to add
        plate_numbers = [result["plate"] for result in self.current_results if result["plate"] != "NoText"]
        
        if not plate_numbers:
            messagebox.showwarning("No Valid Plates", "No readable license plates detected")
            return
        
        add_window = ctk.CTkToplevel(self.root)
        add_window.title("Add to Offender Database")
        add_window.geometry("400x400")
        
        ctk.CTkLabel(add_window, text="Select plate to add:").pack(pady=10)
        
        plate_var = ctk.StringVar(value=plate_numbers[0])
        for plate in plate_numbers:
            ctk.CTkRadioButton(
                add_window,
                text=plate,
                variable=plate_var,
                value=plate
            ).pack(anchor='w', pady=5)
        
        # Status selection
        ctk.CTkLabel(add_window, text="Status:").pack(pady=5)
        status_var = ctk.StringVar(value="Wanted")
        status_options = ["Wanted", "Suspended", "Stolen", "Expired"]
        for status in status_options:
            ctk.CTkRadioButton(
                add_window,
                text=status,
                variable=status_var,
                value=status
            ).pack(anchor='w', pady=5)
        
        # Offense description
        ctk.CTkLabel(add_window, text="Offense Description:").pack(pady=5)
        offense_entry = ctk.CTkEntry(add_window, width=300)
        offense_entry.pack()
        
        def save_to_db():
            plate = plate_var.get()
            status = status_var.get()
            offense = offense_entry.get()
            
            if not offense:
                messagebox.showwarning("Missing Info", "Please enter an offense description")
                return
            
            self.offender_db[plate] = {
                "status": status,
                "offense": offense
            }
            
            messagebox.showinfo("Success", f"Plate {plate} added to database as {status}")
            add_window.destroy()
            
            # Refresh display to show new status
            if hasattr(self, 'image_label') and hasattr(self.image_label, 'image'):
                self.upload_image()  # Reprocess current image
        
        ctk.CTkButton(
            add_window,
            text="Add to Database",
            command=save_to_db
        ).pack(pady=20)
    
    def view_database(self):
        db_window = ctk.CTkToplevel(self.root)
        db_window.title("Offender Database")
        db_window.geometry("600x500")
        
        # Create a frame for the database table
        table_frame = ctk.CTkFrame(db_window)
        table_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Create headers
        headers = ["License Plate", "Status", "Offense"]
        for col, header in enumerate(headers):
            ctk.CTkLabel(
                table_frame,
                text=header,
                font=ctk.CTkFont(weight="bold"),
                width=150,
                height=30,
                corner_radius=5
            ).grid(row=0, column=col, padx=5, pady=5, sticky="nsew")
        
        # Add database entries
        for row, (plate, data) in enumerate(self.offender_db.items(), start=1):
            ctk.CTkLabel(
                table_frame,
                text=plate,
                width=150,
                height=30,
                corner_radius=5
            ).grid(row=row, column=0, padx=5, pady=2, sticky="nsew")
            
            ctk.CTkLabel(
                table_frame,
                text=data["status"],
                width=150,
                height=30,
                corner_radius=5
            ).grid(row=row, column=1, padx=5, pady=2, sticky="nsew")
            
            ctk.CTkLabel(
                table_frame,
                text=data["offense"],
                width=150,
                height=30,
                corner_radius=5,
                wraplength=300
            ).grid(row=row, column=2, padx=5, pady=2, sticky="nsew")
        
        # Configure grid weights
        for i in range(3):
            table_frame.grid_columnconfigure(i, weight=1)
        
        # Close button
        ctk.CTkButton(
            db_window,
            text="Close",
            command=db_window.destroy
        ).pack(pady=10)

if __name__ == "__main__":
    root = ctk.CTk()
    app = LicensePlateApp(root)
    root.mainloop()
