from datetime import date 

def calculate_fine(due_date, return_date):
    """
    Fine = Rupee 5 per day after due_date 
    calculates fine on the basis of how late the book was returned 
    """

    if return_date <= due_date:
        return 0.00
    
    late_days = (return_date - due_date).days
    fine = late_days * 5 
    return fine 


# just for test purpose :- 

if __name__ == "__main__":
    fine1 = calculate_fine(date(2025,1,10) , date(2025,1,10))
    print(f"The fine is {fine1}")

    fine2 = calculate_fine(date(2025, 1, 10) , date(2025,2,10))
    print(f"fine is {fine2}")

    


    