import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.*;

/**
 * Abre cada .jff en JFLAP, ejecuta Multiple Run (autómatas) o Multiple Brute Force Parse (gramáticas)
 * con las cadenas indicadas y guarda la ventana de JFLAP como PNG.
 *
 * Entrada (UTF-8, una línea por archivo):  ruta.jff \t salida.png \t cadena1 \u001f cadena2 ...
 * La cadena vacía (λ) se escribe como una celda vacía.
 * Salida: una línea por archivo con los resultados que mostró JFLAP.
 */
public class Captura {
    static final int ANCHO = 1500, ALTO = 900;

    public static void main(String[] args) throws Exception {
        List<String> lineas = Files.readAllLines(Paths.get(args[0]), StandardCharsets.UTF_8);
        PrintStream out = new PrintStream(new FileOutputStream(args[1], true), true, "UTF-8");
        int limite = args.length > 2 ? Integer.parseInt(args[2]) : 20000;
        SwingUtilities.invokeAndWait(() -> { gui.action.NewAction.showNew(); gui.action.NewAction.hideNew(); });
        for (String linea : lineas) {
            if (linea.isBlank()) continue;
            String[] p = linea.split("\t", -1);
            String[] cadenas = p.length > 2 && !p[2].equals("-") ? p[2].split("\u001f", -1) : new String[0];
            try {
                String r = procesar(new File(p[0]), new File(p[1]), cadenas, limite);
                out.println(p[0] + "\tOK\t" + r);
            } catch (Throwable e) {
                Throwable c = e; while (c.getCause() != null) c = c.getCause();
                c.printStackTrace();
                out.println(p[0] + "\tERROR\t" + c);
            }
        }
        out.close();
        System.exit(0);
    }

    static String procesar(File jff, File png, String[] cadenas, int limite) throws Exception {
        Object obj = new file.XMLCodec().decode(jff, null);
        if (obj instanceof grammar.Grammar && cadenas.length > 0) {
            String r = intentar(obj, png, cadenas, Math.min(limite, 12000), "brute");
            if (!r.contains("\u001f\u001f") && !r.startsWith("\u001f") && !r.endsWith("\u001f")) return "Brute Force: " + r;
            if (Arrays.stream(((grammar.Grammar) obj).getProductions()).allMatch(q -> q.getLHS().length() == 1))
                return "CYK: " + intentar(new file.XMLCodec().decode(jff, null), png, cadenas, limite, "cyk");
            return "Brute Force (incompleto): " + r;
        }
        return intentar(obj, png, cadenas, limite, "auto");
    }

    static String intentar(Object obj, File png, String[] cadenas, int limite, String modo) throws Exception {
        boolean er = obj instanceof regular.RegularExpression;
        int ancho = er ? 900 : ANCHO, alto = er ? 190 : ALTO;
        final gui.environment.EnvironmentFrame[] fr = new gui.environment.EnvironmentFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            fr[0] = gui.environment.FrameFactory.createFrame((Serializable) obj);
            fr[0].setSize(ancho, alto);
            fr[0].setLocation(0, 0);
            fr[0].setVisible(true);
        });
        gui.environment.EnvironmentFrame f = fr[0];
        String resultado = "-";
        try {
            esperar(400);
            if (cadenas.length > 0 && !er) {
                gui.environment.Environment env = f.getEnvironment();
                if (modo.equals("cyk")) {
                    SwingUtilities.invokeLater(() -> new gui.action.MultipleCYKParseAction((gui.environment.GrammarEnvironment) env)
                            .actionPerformed(new java.awt.event.ActionEvent(f, 0, "cyk")));
                    for (int i = 0; i < 20; i++) { esperar(150); cerrarDialogos(); }
                } else {
                    SwingUtilities.invokeLater(() -> {
                        if (obj instanceof automata.Automaton)
                            new gui.action.MultipleSimulateAction((automata.Automaton) obj, env).performAction(f);
                        else
                            new gui.action.MultipleBruteParseAction((gui.environment.GrammarEnvironment) env).performAction(f);
                    });
                    for (int i = 0; i < 12; i++) { esperar(150); cerrarDialogos(); }
                }
                esperar(400);
                JTable tabla = buscar(f.getContentPane(), JTable.class, t -> t.getModel() instanceof gui.sim.multiple.InputTableModel);
                if (tabla == null) throw new IllegalStateException("no se encontró la tabla de Multiple Run");
                SwingUtilities.invokeAndWait(() -> {
                    gui.sim.multiple.InputTableModel m = (gui.sim.multiple.InputTableModel) tabla.getModel();
                    m.clear();
                    for (int i = 0; i < cadenas.length; i++) m.setValueAt(cadenas[i], i, 0);
                });
                JButton correr = buscar(f.getContentPane(), JButton.class, b -> "Run Inputs".equals(b.getText()));
                if (correr == null) throw new IllegalStateException("no se encontró Run Inputs");
                SwingUtilities.invokeLater(correr::doClick);
                long fin = System.currentTimeMillis() + limite;
                String[] res;
                while (true) {
                    esperar(150);
                    cerrarDialogos();
                    res = resultados(tabla, cadenas.length);
                    if (Arrays.stream(res).noneMatch(String::isEmpty) || System.currentTimeMillis() > fin) break;
                }
                resultado = String.join("\u001f", res);
            }
            cerrarDialogos();
            SwingUtilities.invokeAndWait(() -> {
                f.setSize(ancho, alto);
                f.validate();
                // Letra de las tablas más grande para que se lea en el PDF.
                for (JSlider sl : todos(f.getContentPane(), JSlider.class))
                    sl.setValue(sl.getMinimum() + (int) ((sl.getMaximum() - sl.getMinimum()) * 0.62));
            });
            esperar(250);
            JSplitPane sp = buscar(f.getContentPane(), JSplitPane.class, x -> x.getOrientation() == JSplitPane.HORIZONTAL_SPLIT);
            if (sp != null) SwingUtilities.invokeAndWait(() -> { sp.setDividerLocation(0.68); f.validate(); });
            esperar(400);
            guardar(f, png);
        } finally {
            SwingUtilities.invokeAndWait(() -> f.dispose());
            gui.environment.Universe.unregisterFrame(f);
        }
        return resultado;
    }

    static <T> List<T> todos(Container c, Class<T> tipo) {
        List<T> r = new ArrayList<>();
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) r.add(tipo.cast(h));
            if (h instanceof Container) r.addAll(todos((Container) h, tipo));
        }
        return r;
    }

    static String[] resultados(JTable t, int n) {
        String[] r = new String[n];
        int col = t.getColumnCount() - 1;
        for (int i = 0; i < n; i++) {
            Object v = t.getValueAt(i, col);
            r[i] = v == null ? "" : v.toString();
        }
        return r;
    }

    static void guardar(JFrame f, File png) throws Exception {
        png.getParentFile().mkdirs();
        final BufferedImage[] img = new BufferedImage[1];
        SwingUtilities.invokeAndWait(() -> {
            JRootPane raiz = f.getRootPane();
            img[0] = new BufferedImage(raiz.getWidth(), raiz.getHeight(), BufferedImage.TYPE_INT_RGB);
            Graphics2D g = img[0].createGraphics();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
            raiz.paint(g);
            g.dispose();
        });
        ImageIO.write(img[0], "png", png);
    }

    /** Responde los diálogos de JFLAP: «Yes» para seguir simulando cuando hay muchas configuraciones, si no «OK». */
    static void cerrarDialogos() {
        for (Window w : Window.getWindows()) {
            if (!(w instanceof JDialog) || !w.isShowing()) continue;
            // Autómatas de pila: JFLAP pregunta el criterio de aceptación (-Daceptacion=vacia|final).
            String criterio = "vacia".equals(System.getProperty("aceptacion")) ? "Empty Stack" : "Final State";
            for (JLabel et : todos((Container) w, JLabel.class)) System.err.println("diálogo dice: " + et.getText());
            JComboBox<?> lista = buscar((Container) w, JComboBox.class, c -> true);
            if (lista != null) {
                for (int i = 0; i < lista.getItemCount(); i++)
                    if (criterio.equals(String.valueOf(lista.getItemAt(i)))) {
                        final int k = i;
                        try { SwingUtilities.invokeAndWait(() -> lista.setSelectedIndex(k)); } catch (Exception e) { }
                        System.err.println("criterio de aceptación: " + criterio);
                    }
            }
            JButton si = buscar((Container) w, JButton.class, b -> b.getText() != null && b.getText().matches("(?i)yes|s[ií]|continue|ok"));
            if (si != null) {
                String t = si.getText();
                try { SwingUtilities.invokeAndWait(si::doClick); } catch (Exception e) { }
                System.err.println("diálogo respondido: " + t);
            } else w.dispose();
        }
    }

    static void esperar(int ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { } }

    interface Filtro<T> { boolean ok(T t); }

    static <T> T buscar(Container c, Class<T> tipo, Filtro<T> filtro) {
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h) && filtro.ok(tipo.cast(h))) return tipo.cast(h);
            if (h instanceof Container) {
                T r = buscar((Container) h, tipo, filtro);
                if (r != null) return r;
            }
        }
        return null;
    }
}
