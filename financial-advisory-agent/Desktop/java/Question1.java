import java.util.Scanner;

public class Question1{
    public static void main( String args[]){
        Scanner input = new Scanner(System.in);
        System.out.print ("Enter the data Type");
        String datatype = input.nextLine();

         if (datatype.equals("Character")){
            System.out.print ("1");  
            
         }
         else if (datatype.equals("Integer")){
            System.out.print ("2");
            //Character, Integer, Long, Float and Double
             
        }
         else if( datatype.equals("Long")){
            System.out.print ("3");
         }
         else if (datatype.equals("Float")){
            System.out.print ("4");
         }
          else if (datatype.equals("Double")){
            System.out.print ("5");
         }
         else {
            System.out.print("Invalid");
         }

        

            
    }
    
}
