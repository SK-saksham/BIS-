import fitz

def create_dummy_pdf():
    doc = fitz.open()
    
    # Page 1: Cement
    page1 = doc.new_page()
    text1 = """
    Indian Standard IS 8112:2013 covers the requirements for 43 Grade Ordinary Portland Cement.
    This cement is commonly used in structural applications where high strength is required.
    Another related standard is IS 12269 for 53 grade cement.
    """
    page1.insert_text((50, 50), text1)
    
    # Page 2: Steel
    page2 = doc.new_page()
    text2 = """
    IS 1786:2008 specifies the requirements for High Strength Deformed Steel Bars and Wires 
    for Concrete Reinforcement. These bars are essential for earthquake resistant structures.
    """
    page2.insert_text((50, 50), text2)
    
    doc.save("dummy_dataset.pdf")
    print("Created dummy_dataset.pdf")

if __name__ == "__main__":
    create_dummy_pdf()
