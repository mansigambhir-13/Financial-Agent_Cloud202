import java.util.Scanner;

public class Calculator{
    public static void main(String args[]) {
        Scanner input = new Scanner(System.in);
        System.out.print("Enter whether you want add or sub or multiply or divide: ");
        String operation = input.nextLine();
        
        System.out.print("Enter first number: ");
        int num_1 = input.nextInt();
        
        System.out.print("Enter second number: ");
        int num_2 = input.nextInt();

        System.out.print("Whether you want to continue or not ? ")

        void main (String ){
        
        if (operation.equals("add")){
            System.out.println(num_1 + num_2);
        } else if (operation.equals("sub")) {
            System.out.println(num_1 - num_2);
        } else if (operation.equals("multiply")) {
            System.out.println(num_1 * num_2);
        } else if (operation.equals("divide")) {
            System.out.println(num_1 / num_2);
        } else {
            System.out.println("Invalid operation");
        }
        }


        

        input.close();
    }
} 