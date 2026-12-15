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
 * Capturas de JFLAP para gramáticas (Práctica 5).
 *
 * Órdenes (una por línea, campos separados por tabuladores):
 *   transformar  ruta.jff  prefijo  exportada.jff   Convert → Transform Grammar: cada etapa con «Do All»
 *                                                   (prefijo-1-lambda.png, -2-unit.png, -3-useless.png, -4-chomsky.png)
 *                                                   y la gramática en FNC exportada a exportada.jff
 *   tipo         ruta.jff  salida.png               Test → Test for Grammar Type (ventana y diálogo)
 *   cyk          ruta.jff  salida.png  cadena       Input → CYK Parse, completo, con el árbol (Noninverted Tree)
 *   glc2ap       gramatica.jff  salida.png  ap.jff   Convert → Convert CFG to PDA (LL): «Show All», captura y «Export»
 *   ap2glc       ap.jff  salida.png  gramatica.jff   Convert → Convert to Grammar: «Show All», captura y «Export»
 * En resultados.txt queda lo que respondió JFLAP.
 */
public class Gramaticas {
    static final int W = 1400, H = 850;

    public static void main(String[] args) throws Exception {
        List<String> lineas = Files.readAllLines(Paths.get(args[0]), StandardCharsets.UTF_8);
        PrintStream out = new PrintStream(new FileOutputStream(args[1], true), true, "UTF-8");
        SwingUtilities.invokeAndWait(() -> { gui.action.NewAction.showNew(); gui.action.NewAction.hideNew(); });
        for (String linea : lineas) {
            if (linea.isBlank()) continue;
            String[] p = linea.split("\t", -1);
            try {
                String r;
                switch (p[0]) {
                    case "transformar": r = transformar(new File(p[1]), p[2], new File(p[3])); break;
                    case "tipo": r = tipo(new File(p[1]), new File(p[2])); break;
                    case "cyk": r = cyk(new File(p[1]), new File(p[2]), p[3]); break;
                    case "glc2ap": r = convertir(new File(p[1]), new File(p[2]), new File(p[3]), true); break;
                    case "ap2glc": r = convertir(new File(p[1]), new File(p[2]), new File(p[3]), false); break;
                    default: throw new IllegalArgumentException("orden desconocida " + p[0]);
                }
                out.println(p[1] + "\t" + p[0] + "\tOK\t" + r);
            } catch (Throwable e) {
                Throwable c = e; while (c.getCause() != null) c = c.getCause();
                c.printStackTrace();
                out.println(p[1] + "\t" + p[0] + "\tERROR\t" + c);
            }
            for (Window w : Window.getWindows()) SwingUtilities.invokeAndWait(w::dispose);
        }
        out.close();
        System.exit(0);
    }

    static gui.environment.EnvironmentFrame abrir(File jff) throws Exception {
        Object obj = new file.XMLCodec().decode(jff, null);
        final gui.environment.EnvironmentFrame[] fr = new gui.environment.EnvironmentFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            fr[0] = gui.environment.FrameFactory.createFrame((Serializable) obj);
            fr[0].setSize(W, H);
            fr[0].setLocation(0, 0);
            fr[0].setVisible(true);
        });
        esperar(500);
        return fr[0];
    }

    // ------------------------------------------------------------------ Transform Grammar
    static String transformar(File jff, String prefijo, File exportada) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff);
        gui.environment.GrammarEnvironment env = (gui.environment.GrammarEnvironment) f.getEnvironment();
        SwingUtilities.invokeLater(() -> new gui.action.GrammarTransformAction(env).actionPerformed(new java.awt.event.ActionEvent(f, 0, "t")));
        List<String> etapas = new ArrayList<>();
        Set<String> vistas = new HashSet<>();
        for (int vuelta = 0; vuelta < 8; vuelta++) {
            List<String> avisos = new ArrayList<>();
            String pestana = null;
            for (int t = 0; t < 30; t++) {          // espera a que aparezca la pestaña de la etapa siguiente
                esperar(250);
                avisos.addAll(cerrarDialogos());
                pestana = pestanaActual(env);
                if (pestana != null && !pestana.equals("Editor") && !vistas.contains(pestana)) break;
            }
            if (pestana == null || pestana.equals("Editor") || vistas.contains(pestana)) break;
            vistas.add(pestana);
            AbstractButton todo = boton(f, "Do All");
            if (todo == null) break;
            SwingUtilities.invokeAndWait(todo::doClick);
            esperar(800);
            avisos.addAll(cerrarDialogos());
            String clave = pestana.toLowerCase().startsWith("lambda") ? "lambda" : pestana.toLowerCase().startsWith("unit") ? "unit"
                    : pestana.toLowerCase().startsWith("useless") ? "useless" : "chomsky";
            int n = Arrays.asList("lambda", "unit", "useless", "chomsky").indexOf(clave) + 1;
            ajustar(f);
            pintar(f.getRootPane(), new File(prefijo + "-" + n + "-" + clave + ".png"));
            etapas.add(clave + (avisos.isEmpty() ? "" : "(" + String.join(" / ", avisos) + ")"));
            if (clave.equals("chomsky")) {
                Set<Window> antes = new HashSet<>(Arrays.asList(Window.getWindows()));
                AbstractButton exp = boton(f, "Export");
                SwingUtilities.invokeAndWait(exp::doClick);
                esperar(900);
                for (Window w : Window.getWindows())
                    if (!antes.contains(w) && w instanceof gui.environment.EnvironmentFrame && w.isShowing()) {
                        Object g = ((gui.environment.EnvironmentFrame) w).getEnvironment().getObject();
                        new file.XMLCodec().encode((Serializable) g, exportada, null);
                        etapas.add("exportada");
                    }
                break;
            }
            AbstractButton seguir = boton(f, "Proceed");
            if (seguir == null || !seguir.isEnabled()) break;
            SwingUtilities.invokeLater(seguir::doClick);
        }
        return String.join(", ", etapas);
    }

    static String pestanaActual(gui.environment.Environment env) {
        JTabbedPane t = env.tabbed;
        return t == null || t.getTabCount() == 0 ? null : t.getTitleAt(t.getSelectedIndex());
    }

    // ------------------------------------------------------------------ Test for Grammar Type
    static String tipo(File jff, File png) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff);
        gui.environment.GrammarEnvironment env = (gui.environment.GrammarEnvironment) f.getEnvironment();
        SwingUtilities.invokeAndWait(() -> f.setSize(900, 520));
        SwingUtilities.invokeLater(() -> new gui.action.GrammarTypeTestAction(env).actionPerformed(new java.awt.event.ActionEvent(f, 0, "t")));
        esperar(1200);
        StringBuilder texto = new StringBuilder();
        Rectangle area = f.getBounds();
        for (Window w : Window.getWindows())
            if (w instanceof JDialog && w.isShowing()) {
                for (JLabel l : todos((Container) w, JLabel.class)) if (l.getText() != null) texto.append(l.getText()).append(' ');
                Rectangle d = w.getBounds();
                SwingUtilities.invokeAndWait(() -> w.setLocation(f.getX() + (f.getWidth() - d.width) / 2, f.getY() + f.getHeight() - d.height - 40));
                esperar(300);
                area = area.union(w.getBounds());
            }
        esperar(300);
        BufferedImage im = new Robot().createScreenCapture(area);
        png.getParentFile().mkdirs();
        ImageIO.write(im, "png", png);
        cerrarDialogos();
        return texto.toString().trim();
    }

    // ------------------------------------------------------------------ CYK Parse
    static String cyk(File jff, File png, String cadena) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff);
        gui.environment.GrammarEnvironment env = (gui.environment.GrammarEnvironment) f.getEnvironment();
        SwingUtilities.invokeLater(() -> new gui.action.CYKParseAction(env).actionPerformed(new java.awt.event.ActionEvent(f, 0, "c")));
        esperar(800);
        cerrarDialogos();
        esperar(300);
        JTextField entrada = buscar(f.getContentPane(), JTextField.class);
        SwingUtilities.invokeAndWait(() -> entrada.setText(cadena));
        SwingUtilities.invokeAndWait(boton(f, "Start")::doClick);
        esperar(500);
        AbstractButton paso = boton(f, "Step");
        for (int i = 0; i < 300 && paso.isEnabled(); i++) { SwingUtilities.invokeAndWait(paso::doClick); esperar(40); }
        String veredicto = "";
        for (JLabel l : todos(f.getContentPane(), JLabel.class))
            if (l.getText() != null && l.getText().startsWith("String is")) veredicto = l.getText();
        ajustar(f);
        esperar(400);
        pintar(f.getRootPane(), png);
        return veredicto;
    }

    // ------------------------------------------------------------------ conversiones GIC ↔ AP
    static String convertir(File jff, File png, File exportada, boolean deGramatica) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff);
        gui.environment.Environment env = f.getEnvironment();
        SwingUtilities.invokeLater(() -> {
            java.awt.event.ActionEvent ev = new java.awt.event.ActionEvent(f, 0, "c");
            if (deGramatica) new gui.action.ConvertCFGLL((gui.environment.GrammarEnvironment) env).actionPerformed(ev);
            else new gui.action.ConvertPDAToGrammarAction((gui.environment.AutomatonEnvironment) env).actionPerformed(ev);
        });
        List<String> avisos = new ArrayList<>();
        AbstractButton todo = null;
        for (int t = 0; t < 30 && todo == null; t++) { esperar(250); avisos.addAll(cerrarDialogos()); todo = boton(f, "Show All"); }
        if (todo == null) {
            StringBuilder b = new StringBuilder();
            for (AbstractButton x : todos(f.getContentPane(), AbstractButton.class)) b.append('[').append(x.getText()).append(']');
            throw new IllegalStateException("sin «Show All»: " + b + " avisos=" + avisos);
        }
        SwingUtilities.invokeAndWait(todo::doClick);
        esperar(900);
        avisos.addAll(cerrarDialogos());
        ajustar(f);
        // AP → GIC: letra de la tabla más chica para que quepan más producciones.
        // GIC → AP: tabla y autómata más grandes (la ventana muestra pocas producciones y un AP de tres estados).
        final double escala = deGramatica ? 0.55 : 0.35;
        SwingUtilities.invokeAndWait(() -> {
            for (JSlider s : todos(f.getContentPane(), JSlider.class))
                s.setValue(s.getMinimum() + (int) ((s.getMaximum() - s.getMinimum())
                        * (titulo(s).startsWith("Automaton") ? 0.28 : escala)));   // el AP completo a la vista
        });
        esperar(400);
        pintar(f.getRootPane(), png);
        Set<Window> antes = new HashSet<>(Arrays.asList(Window.getWindows()));
        AbstractButton exp = boton(f, "Export");
        SwingUtilities.invokeLater(exp::doClick);
        for (int t = 0; t < 12; t++) { esperar(300); avisos.addAll(cerrarDialogos()); }
        String r = "sin exportar";
        for (Window w : Window.getWindows())
            if (!antes.contains(w) && w instanceof gui.environment.EnvironmentFrame && w.isShowing()) {
                Object g = ((gui.environment.EnvironmentFrame) w).getEnvironment().getObject();
                new file.XMLCodec().encode((Serializable) g, exportada, null);
                r = "exportada";
            }
        return r + (avisos.isEmpty() ? "" : " (" + String.join(" / ", avisos) + ")");
    }

    // ------------------------------------------------------------------ utilidades
    static List<String> cerrarDialogos() {
        List<String> textos = new ArrayList<>();
        for (Window w : Window.getWindows()) {
            if (!(w instanceof JDialog) || !w.isShowing()) continue;
            for (JLabel l : todos((Container) w, JLabel.class)) if (l.getText() != null) textos.add(l.getText());
            AbstractButton ok = null;
            for (AbstractButton b : todos((Container) w, AbstractButton.class))
                if (b.getText() != null && b.getText().matches("(?i)ok|yes|s[ií]")) ok = b;
            if (ok != null) { final AbstractButton bb = ok; try { SwingUtilities.invokeAndWait(bb::doClick); } catch (Exception e) { } }
            else w.dispose();
        }
        return textos;
    }

    /** Título del borde (TitledBorder) más cercano que rodea al componente. */
    static String titulo(Component c) {
        for (Component x = c; x != null; x = x.getParent())
            if (x instanceof JComponent && ((JComponent) x).getBorder() instanceof javax.swing.border.TitledBorder)
                return ((javax.swing.border.TitledBorder) ((JComponent) x).getBorder()).getTitle();
        return "";
    }

    static AbstractButton boton(Container c, String texto) {
        for (AbstractButton b : todos(c, AbstractButton.class))
            if (texto.equals(b.getText()) && b.isShowing()) return b;
        return null;
    }

    static void ajustar(gui.environment.EnvironmentFrame f) throws Exception {
        SwingUtilities.invokeAndWait(() -> {
            f.setSize(W, H);
            f.validate();
            for (JSlider s : todos(f.getContentPane(), JSlider.class))
                s.setValue(s.getMinimum() + (int) ((s.getMaximum() - s.getMinimum()) * 0.55));
        });
        esperar(300);
    }

    static void pintar(JRootPane raiz, File png) throws Exception {
        png.getAbsoluteFile().getParentFile().mkdirs();
        final BufferedImage[] img = new BufferedImage[1];
        SwingUtilities.invokeAndWait(() -> {
            img[0] = new BufferedImage(raiz.getWidth(), raiz.getHeight(), BufferedImage.TYPE_INT_RGB);
            Graphics2D g = img[0].createGraphics();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
            raiz.paint(g);
            g.dispose();
        });
        ImageIO.write(img[0], "png", png);
    }

    static <T> List<T> todos(Container c, Class<T> tipo) {
        List<T> r = new ArrayList<>();
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) r.add(tipo.cast(h));
            if (h instanceof Container) r.addAll(todos((Container) h, tipo));
        }
        return r;
    }

    static <T> T buscar(Container c, Class<T> tipo) {
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h) && h.isShowing()) return tipo.cast(h);
            if (h instanceof Container) { T r = buscar((Container) h, tipo); if (r != null) return r; }
        }
        return null;
    }

    static void esperar(int ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { } }
}
