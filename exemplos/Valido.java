public class Valido {
    static final double PI = 3.14159;

    public static void main(String[] args) {
        int contador = 0;
        long grande = 100L;
        int hex = 0xFF;
        float f = 2.5f;
        char letra = 'a';
        char quebra = '\n';
        boolean ok = true;
        String msg = "Olá, \"mundo\"!";

        for (int i = 0; i < 10; i++) {
            contador += i;
            if (contador >= 20 && ok) {
                System.out.println(msg);
            }
        }
        contador >>>= 1;
    }
}
