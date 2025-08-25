// Firts take input from user and what operation is wanted addition or sub
//based on that take two inputs and do the operation
import java.util.Scanner;

public class First{
    public static void main(String args[]){
        Scanner input = new Scanner(System.in);
        System.out.print("Enter whether u want add or sub");
        String operation = input.nextLine();
        int num_1 = input.nextInt();
        int num_2 = input.nextInt();
        if (operation.equals("add")){
            System.out.println(num_1+num_2);
            



        
        }




    }

}