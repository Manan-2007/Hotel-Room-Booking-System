/**
 * Everything the program prints goes through here, so every screen has the same # boxes.
 * All methods are static: we call Display.header("...") without creating a Display object.
 */
public class Display {
    private static final int WIDTH = 66; // total width of every box

    /** The big title shown once when the program starts. */
    public static void banner() {
        System.out.println();
        footer();
        line("");
        center("H O T E L   R O O M   B O O K I N G   S Y S T E M");
        center("Java Project  |  Manan  -  Atharv  -  Arshpreet");
        line("");
        footer();
    }

    /** Top of a box with a title, e.g. ####  BOOK A ROOM  #### */
    public static void header(String title) {
        System.out.println();
        footer();
        line(title);
        footer();
    }

    /** One row inside a box: "#  text            #". Long text is cut so the box stays straight. */
    public static void line(String text) {
        int space = WIDTH - 6;
        if (text.length() > space) text = text.substring(0, space);
        System.out.println("#  " + text + " ".repeat(space - text.length()) + "  #");
    }

    /** A row with the text in the middle. */
    public static void center(String text) {
        int space = WIDTH - 6;
        int left = Math.max(0, (space - text.length()) / 2);
        line(" ".repeat(left) + text);
    }

    /** A thin line inside a box. */
    public static void divider() {
        System.out.println("#" + "-".repeat(WIDTH - 2) + "#");
    }

    /** A full line of #, used for the top and bottom of every box. */
    public static void footer() {
        System.out.println("#".repeat(WIDTH));
    }

    /** "[STEP 2/4] Choose a room" - shows where the user is in a longer task. */
    public static void step(int number, int total, String text) {
        System.out.println();
        System.out.println("[STEP " + number + "/" + total + "]  " + text);
        System.out.println("-".repeat(WIDTH));
    }

    /** Explains what the program is doing behind the scenes, e.g. ">> Checking 10 rooms...". */
    public static void info(String text)  { System.out.println("   >> " + text); }
    public static void ok(String text)    { System.out.println("   [  OK  ] " + text); }
    public static void error(String text) { System.out.println("   [ FAIL ] " + text); }

    /**
     * A small loading bar:  Saving booking  [####################] 100%
     * Thread.sleep() pauses the program for a few milliseconds between each #, so you can see it fill.
     */
    public static void progress(String text) {
        int blocks = 20;
        for (int i = 0; i <= blocks; i++) {
            String bar = "#".repeat(i) + ".".repeat(blocks - i);
            System.out.print("\r   " + text + "  [" + bar + "] " + (i * 100 / blocks) + "%");
            try {
                Thread.sleep(25);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
        System.out.println();
    }
}
