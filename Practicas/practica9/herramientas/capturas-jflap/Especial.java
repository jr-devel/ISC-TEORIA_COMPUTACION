import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.*;

/**
 * Capturas de JFLAP que no son Multiple Run. Una orden por línea (campos separados por tabulador):
 *   paso   jff  png  entrada  pasos          Input → Step with Closure, avanzando «pasos» símbolos
 *   fare   jff  png  q1,q2,…  hasta  final?  Convert FA to RE eliminando los estados en ese orden
 *                                           (sólo los primeros «hasta»); final=si exporta y muestra la ER
 *   equiv  jff  png  jff2                    Test → Compare Equivalence entre los dos autómatas
 *   multi  jff  png  cadenas(\u001f)        Multiple Run (igual que Captura)
 * Escribe en la salida el resultado de cada orden (configuraciones, expresión o veredicto).
 */
public class Especial {
    static final int W = 1500, H = 900;

    public static void main(String[] args) throws Exception {
        SwingUtilities.invokeAndWait(() -> { gui.action.NewAction.showNew(); gui.action.NewAction.hideNew(); });
        PrintStream out = new PrintStream(new FileOutputStream(args[1], true), true, "UTF-8");
        for (String l : Files.readAllLines(Paths.get(args[0]), StandardCharsets.UTF_8)) {
            if (l.isBlank() || l.startsWith("#")) continue;
            String[] p = l.split("\t", -1);
            try {
                String r;
                switch (p[0]) {
                    case "paso": r = paso(new File(p[1]), new File(p[2]), p[3], Integer.parseInt(p[4])); break;
                    case "pasoap": r = pasoAP(new File(p[1]), new File(p[2]), p[3], Integer.parseInt(p[4])); break;
                    case "pasotm": r = pasoTM(new File(p[1]), new File(p[2]), p[3], Integer.parseInt(p[4])); break;
                    case "fare": r = fare(new File(p[1]), new File(p[2]), p[3], Integer.parseInt(p[4]), p.length > 5 && p[5].equals("si")); break;
                    case "vista": r = vista(new File(p[1]), new File(p[2]), Integer.parseInt(p[3]), Integer.parseInt(p[4])); break;
                    case "equiv": r = equiv(new File(p[1]), new File(p[2]), new File(p[3])); break;
                    default: r = "orden desconocida";
                }
                out.println(p[2] + "\tOK\t" + r);
            } catch (Throwable e) {
                Throwable c = e; while (c.getCause() != null) c = c.getCause();
                c.printStackTrace();
                out.println(p[2] + "\tERROR\t" + c);
            }
            cerrarTodo();
        }
        System.exit(0);
    }

    // ------------------------------------------------------------------ utilidades
    static gui.environment.EnvironmentFrame abrir(File jff, int x, int y, int w, int h) throws Exception {
        Object obj = new file.XMLCodec().decode(jff, null);
        final gui.environment.EnvironmentFrame[] fr = new gui.environment.EnvironmentFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            fr[0] = gui.environment.FrameFactory.createFrame((Serializable) obj);
            fr[0].setBounds(x, y, w, h);
            fr[0].setVisible(true);
        });
        esperar(500);
        return fr[0];
    }

    static void cerrarTodo() throws Exception {
        SwingUtilities.invokeAndWait(() -> {
            for (Window w : Window.getWindows()) if (w.isShowing()) w.dispose();
            for (gui.environment.EnvironmentFrame f : gui.environment.Universe.frames()) gui.environment.Universe.unregisterFrame(f);
        });
        esperar(200);
    }

    static void esperar(int ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { } }

    static void ajustar(JFrame f, int w, int h) throws Exception {
        SwingUtilities.invokeAndWait(() -> { f.setSize(w, h); f.validate(); });
        esperar(300);
    }

    static void pintar(Component raiz, File png) throws Exception {
        png.getParentFile().mkdirs();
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

    /** Captura de la pantalla virtual (incluye diálogos y varias ventanas), recortada a la zona usada. */
    static void pantalla(File png, Rectangle zona) throws Exception {
        esperar(500);
        BufferedImage img = new Robot().createScreenCapture(zona);
        png.getParentFile().mkdirs();
        ImageIO.write(img, "png", png);
    }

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

    static Object campo(Object o, String nombre) throws Exception {
        for (Class<?> c = o.getClass(); c != null; c = c.getSuperclass()) {
            try { Field f = c.getDeclaredField(nombre); f.setAccessible(true); return f.get(o); }
            catch (NoSuchFieldException e) { }
        }
        throw new NoSuchFieldException(nombre);
    }

    static int constante(Class<?> c, String nombre) throws Exception {
        Field f = c.getDeclaredField(nombre); f.setAccessible(true); return f.getInt(null);
    }

    static automata.State estado(automata.Automaton a, String nombre) {
        for (automata.State s : a.getStates()) if (s.getName().equals(nombre)) return s;
        throw new IllegalArgumentException("no existe el estado " + nombre);
    }

    // ------------------------------------------------------------------ paso a paso
    static String paso(File jff, File png, String entrada, int pasos) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff, 0, 0, W, H);
        automata.Automaton a = (automata.Automaton) f.getEnvironment().getObject();
        SwingUtilities.invokeAndWait(() -> {
            automata.fsa.FSAStepWithClosureSimulator sim = new automata.fsa.FSAStepWithClosureSimulator(a);
            automata.Configuration[] conf = sim.getInitialConfigurations(entrada);
            new gui.action.SimulateAction(a, f.getEnvironment()).handleInteraction(a, sim, conf, entrada);
        });
        esperar(500);
        JButton step = buscar(f.getContentPane(), JButton.class, b -> "Step".equals(b.getText()));
        if (step == null) throw new IllegalStateException("no se encontró Step");
        for (int i = 0; i < pasos; i++) { SwingUtilities.invokeAndWait(step::doClick); esperar(250); }
        ajustar(f, W, H);
        JSplitPane sp = buscar(f.getContentPane(), JSplitPane.class, x -> true);
        if (sp != null) SwingUtilities.invokeAndWait(() -> { sp.setDividerLocation(0.62); f.validate(); });
        esperar(400);
        pintar(f.getRootPane(), png);
        return "pasos=" + pasos;
    }

    /** Autómata de pila: Input → Step by State, con el criterio de -Daceptacion; «pasos» clics en Step. */
    static String pasoAP(File jff, File png, String entrada, int pasos) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff, 0, 0, W, H);
        automata.Automaton a = (automata.Automaton) f.getEnvironment().getObject();
        SwingUtilities.invokeLater(() -> {
            automata.pda.PDAStepByStateSimulator sim = new automata.pda.PDAStepByStateSimulator(a);
            automata.Configuration[] conf = sim.getInitialConfigurations(entrada);   // pregunta el criterio
            new gui.action.SimulateAction(a, f.getEnvironment()).handleInteraction(a, sim, conf, entrada);
        });
        for (int i = 0; i < 12; i++) { esperar(150); Captura.cerrarDialogos(); }
        JButton step = null;
        for (int i = 0; i < 20 && step == null; i++) {
            esperar(150);
            step = buscar(f.getContentPane(), JButton.class, b -> "Step".equals(b.getText()));
        }
        if (step == null) throw new IllegalStateException("no se encontró Step");
        final JButton boton = step;
        for (int i = 0; i < pasos; i++) {
            SwingUtilities.invokeLater(boton::doClick);
            esperar(120);
            Captura.cerrarDialogos();
        }
        esperar(300);
        Captura.cerrarDialogos();
        ajustar(f, W, H);
        JSplitPane sp = buscar(f.getContentPane(), JSplitPane.class, x -> true);
        if (sp != null) SwingUtilities.invokeAndWait(() -> { sp.setDividerLocation(0.55); f.validate(); });
        esperar(400);
        pintar(f.getRootPane(), png);
        // Trace de JFLAP sobre la configuración aceptada o, si no hay, la que avanzó más en la entrada.
        gui.sim.ConfigurationPane cp = buscar(f.getContentPane(), gui.sim.ConfigurationPane.class, x -> true);
        String info = "pasos=" + pasos;
        if (cp != null) {
            automata.Configuration elegida = null;
            int menor = Integer.MAX_VALUE;
            for (automata.Configuration c : cp.getConfigurations()) {
                automata.pda.PDAConfiguration pc = (automata.pda.PDAConfiguration) c;
                int resto = pc.getUnprocessedInput().length();
                if (c.isAccept()) { elegida = c; break; }
                if (resto < menor) { menor = resto; elegida = c; }
            }
            if (elegida != null) {
                final automata.Configuration c = elegida;
                final gui.sim.TraceWindow[] tw = new gui.sim.TraceWindow[1];
                SwingUtilities.invokeAndWait(() -> { tw[0] = new gui.sim.TraceWindow(c); tw[0].setBounds(0, 0, 560, 860); tw[0].setVisible(true); });
                esperar(600);
                File traza = new File(png.getPath().replace(".png", "-traza.png"));
                pintar(tw[0].getRootPane(), traza);
                SwingUtilities.invokeAndWait(() -> tw[0].dispose());
                automata.pda.PDAConfiguration pc = (automata.pda.PDAConfiguration) c;
                info += " estado=" + c.getCurrentState().getName() + " resto=" + pc.getUnprocessedInput()
                        + " pila=" + pc.getStack().toString() + " acepta=" + c.isAccept();
            }
        }
        return info;
    }

    /** Máquina de Turing: Input → Step con la entrada (cintas separadas por |), «pasos» clics en Step. */
    static String pasoTM(File jff, File png, String entrada, int pasos) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff, 0, 0, W, H);
        automata.Automaton a = (automata.Automaton) f.getEnvironment().getObject();
        SwingUtilities.invokeAndWait(() -> {
            automata.turing.TMSimulator sim = new automata.turing.TMSimulator(a);
            String[] cintas = entrada.split("\\|", -1);
            int n = ((automata.turing.TuringMachine) a).tapes();
            String[] todas = new String[n];
            for (int i = 0; i < n; i++) todas[i] = i < cintas.length ? cintas[i] : "";
            automata.Configuration[] conf = sim.getInitialConfigurations(todas);
            new gui.action.SimulateAction(a, f.getEnvironment()).handleInteraction(a, sim, conf, todas);
        });
        esperar(500);
        JButton step = buscar(f.getContentPane(), JButton.class, b -> "Step".equals(b.getText()));
        if (step == null) throw new IllegalStateException("no se encontró Step");
        // -Despera=ms entre pulsaciones (40 por omisión); con 0 se pulsa en bloques de 200, para corridas largas
        int espera = Integer.parseInt(System.getProperty("espera", "40"));
        if (espera > 0) {
            for (int i = 0; i < pasos; i++) { SwingUtilities.invokeAndWait(step::doClick); esperar(espera); }
        } else {
            for (int i = 0; i < pasos; i += 200) {
                final int n = Math.min(200, pasos - i);
                SwingUtilities.invokeAndWait(() -> { for (int k = 0; k < n; k++) step.doClick(0); });
            }
        }
        esperar(300);
        ajustar(f, W, H);
        JSplitPane sp = buscar(f.getContentPane(), JSplitPane.class, x -> true);
        if (sp != null) SwingUtilities.invokeAndWait(() -> { sp.setDividerLocation(0.55); f.validate(); });
        esperar(400);
        pintar(f.getRootPane(), png);
        String info = "pasos=" + pasos;
        if ("si".equals(System.getProperty("traza"))) {
            // Trace de JFLAP: la ventana con todas las configuraciones desde la inicial
            gui.sim.ConfigurationPane cp = buscar(f.getContentPane(), gui.sim.ConfigurationPane.class, x -> true);
            automata.Configuration[] cs = cp == null ? new automata.Configuration[0] : cp.getConfigurations();
            if (cs.length > 0) {
                final automata.Configuration c = cs[0];
                final gui.sim.TraceWindow[] tw = new gui.sim.TraceWindow[1];
                SwingUtilities.invokeAndWait(() -> { tw[0] = new gui.sim.TraceWindow(c); tw[0].setBounds(0, 0, 760, 980); tw[0].setVisible(true); });
                esperar(600);
                SwingUtilities.invokeAndWait(() -> {       // la ventana abre al final del recorrido: se lleva al inicio
                    for (JScrollPane sp2 : todosLos(tw[0].getContentPane(), JScrollPane.class)) sp2.getVerticalScrollBar().setValue(0);
                });
                esperar(300);
                pintar(tw[0].getRootPane(), new File(png.getPath().replace(".png", "-traza.png")));
                SwingUtilities.invokeAndWait(() -> tw[0].dispose());
                info += " estado=" + c.getCurrentState().getName() + " acepta=" + c.isAccept();
            }
        }
        return info;
    }

    /** Sólo el editor (el diagrama completo) en una ventana de ancho × alto. */
    static String vista(File jff, File png, int w, int h) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff, 0, 0, w, h);
        esperar(800);
        pintar(f.getRootPane(), png);
        return "vista";
    }

    static <T> java.util.List<T> todosLos(Container c, Class<T> tipo) {
        java.util.List<T> r = new java.util.ArrayList<>();
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) r.add(tipo.cast(h));
            if (h instanceof Container) r.addAll(todosLos((Container) h, tipo));
        }
        return r;
    }

    // ------------------------------------------------------------------ FA a ER
    static String fare(File jff, File png, String orden, int hasta, boolean exportar) throws Exception {
        gui.environment.EnvironmentFrame f = abrir(jff, 0, 0, W, H);
        gui.environment.AutomatonEnvironment env = (gui.environment.AutomatonEnvironment) f.getEnvironment();
        SwingUtilities.invokeAndWait(() -> new gui.action.ConvertFSAToREAction(env).actionPerformed(new java.awt.event.ActionEvent(f, 0, "")));
        esperar(500);
        JButton doIt = buscar(f.getContentPane(), JButton.class, b -> "Do It".equals(b.getText()));
        gui.regular.FSAToREController ctl = (gui.regular.FSAToREController) campo(doIt.getAction(), "val$controller");
        automata.fsa.FiniteStateAutomaton aut = (automata.fsa.FiniteStateAutomaton) campo(ctl, "automaton");
        Class<?> C = gui.regular.FSAToREController.class;
        int CREAR = constante(C, "CREATE_SINGLE_FINAL"), COLAPSAR = constante(C, "COLLAPSE_STATES");
        // Pasos automáticos hasta llegar a «Remove States» (el estado final nuevo se coloca a la derecha).
        for (int i = 0; i < 20 && (int) campo(ctl, "currentStep") < COLAPSAR; i++) {
            int paso = (int) campo(ctl, "currentStep");
            if (paso == CREAR) {
                int maxX = 0, sumY = 0;
                for (automata.State s : aut.getStates()) { maxX = Math.max(maxX, s.getPoint().x); sumY += s.getPoint().y; }
                Point p = new Point(maxX + 140, sumY / Math.max(1, aut.getStates().length));
                SwingUtilities.invokeAndWait(() -> ctl.stateCreate(p));
            } else {
                SwingUtilities.invokeAndWait(ctl::moveNextStep);
            }
            esperar(200);
        }
        String[] nombres = orden.isEmpty() ? new String[0] : orden.split(",");
        for (int i = 0; i < Math.min(hasta, nombres.length); i++) {
            automata.State s = estado(aut, nombres[i]);
            SwingUtilities.invokeAndWait(() -> { if (ctl.stateCollapse(s)) ctl.finalizeStateRemove(); });
            esperar(300);
            SwingUtilities.invokeAndWait(() -> {
                for (Window w : Window.getWindows()) if (w instanceof gui.regular.TransitionWindow) w.dispose();
            });
        }
        String re = (String) campo(ctl, "computedRE");
        ajustar(f, W, H);
        SwingUtilities.invokeAndWait(() -> {
            for (JSlider sl : todos(f.getContentPane(), JSlider.class))
                sl.setValue(sl.getMinimum() + (int) ((sl.getMaximum() - sl.getMinimum()) * 0.5));
            f.validate();
        });
        esperar(300);
        if (exportar && re != null) {
            SwingUtilities.invokeAndWait(() -> f.setBounds(0, 0, W, H - 190));
            SwingUtilities.invokeAndWait(ctl::export);
            esperar(600);
            for (gui.environment.EnvironmentFrame g : gui.environment.Universe.frames())
                if (g != f) SwingUtilities.invokeAndWait(() -> {
                    g.setBounds(0, H - 190, W, 190);
                    for (JSlider sl : todos(g.getContentPane(), JSlider.class))
                        sl.setValue(sl.getMinimum() + (int) ((sl.getMaximum() - sl.getMinimum()) * 0.75));
                    g.validate();
                    g.toFront();
                });
            esperar(600);
            pantalla(png, new Rectangle(0, 0, W, H));
        } else {
            pintar(f.getRootPane(), png);
        }
        return re == null ? "(sin terminar)" : re;
    }

    // ------------------------------------------------------------------ equivalencia
    static String equiv(File jff, File png, File otro) throws Exception {
        gui.environment.EnvironmentFrame b;
        if (Files.readString(otro.toPath()).contains("<type>re</type>")) {
            b = afnDeER(otro);
            SwingUtilities.invokeAndWait(() -> b.setBounds(W * 2 / 5, 0, W * 3 / 5, H));
        } else b = abrir(otro, W * 2 / 5, 0, W * 3 / 5, H);
        gui.environment.EnvironmentFrame a = abrir(jff, 0, 0, W * 2 / 5, H);
        SwingUtilities.invokeLater(() -> new gui.action.DFAEqualityAction(
                (automata.fsa.FiniteStateAutomaton) a.getEnvironment().getObject(), a.getEnvironment())
                .actionPerformed(new java.awt.event.ActionEvent(a, 0, "")));
        // Primer diálogo: elegir el otro autómata (ya está seleccionado el único que hay) y aceptar.
        JDialog d = esperarDialogo(5000);
        if (d == null) throw new IllegalStateException("no apareció el diálogo de comparación");
        pantalla(new File(png.getPath().replace(".png", "-elegir.png")), new Rectangle(0, 0, W, H));
        JButton ok = buscar(d.getContentPane(), JButton.class, x -> "OK".equals(x.getText()));
        SwingUtilities.invokeLater(ok::doClick);
        esperar(800);
        JDialog d2 = esperarDialogo(5000);
        String veredicto = "?";
        if (d2 != null) {
            JLabel lbl = buscar(d2.getContentPane(), JLabel.class, x -> x.getText() != null && x.getText().contains("equivalent"));
            if (lbl != null) veredicto = lbl.getText();
            else {
                JOptionPane op = buscar(d2.getContentPane(), JOptionPane.class, x -> true);
                if (op != null) veredicto = String.valueOf(op.getMessage());
            }
        }
        pantalla(png, new Rectangle(0, 0, W, H));
        return veredicto;
    }

    static <T> List<T> todos(Container c, Class<T> tipo) {
        List<T> r = new ArrayList<>();
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) r.add(tipo.cast(h));
            if (h instanceof Container) r.addAll(todos((Container) h, tipo));
        }
        return r;
    }

    /** Reacomoda los estados con Graphviz (dot) para que el AFN exportado por JFLAP se lea bien. */
    static void disponer(automata.Automaton a, int w, int h) throws Exception {
        StringBuilder sb = new StringBuilder("digraph G { mode=KK; overlap=false; sep=\"+14\"; node [shape=circle,width=0.5,fixedsize=true]; edge [len=1.3];\n");
        for (automata.State s : a.getStates()) sb.append("\"").append(s.getID()).append("\";\n");
        for (automata.Transition t : a.getTransitions())
            sb.append("\"").append(t.getFromState().getID()).append("\" -> \"").append(t.getToState().getID()).append("\" [label=\"").append(t.getDescription().replace("\"", "")).append("\"];\n");
        sb.append("}\n");
        Process pr = new ProcessBuilder("neato", "-Tplain").start();
        try (OutputStream os = pr.getOutputStream()) { os.write(sb.toString().getBytes(StandardCharsets.UTF_8)); }
        List<String> lineas = new BufferedReader(new InputStreamReader(pr.getInputStream(), StandardCharsets.UTF_8)).lines().toList();
        double gw = 1, gh = 1;
        Map<Integer, double[]> pos = new HashMap<>();
        for (String l : lineas) {
            String[] t = l.split(" ");
            if (t[0].equals("graph")) { gw = Double.parseDouble(t[2]); gh = Double.parseDouble(t[3]); }
            if (t[0].equals("node")) pos.put(Integer.parseInt(t[1].replace("\"", "")), new double[]{Double.parseDouble(t[2]), Double.parseDouble(t[3])});
        }
        double esc = Math.min((w - 120) / gw, (h - 120) / gh);
        for (automata.State s : a.getStates()) {
            double[] p = pos.get(s.getID());
            if (p != null) s.setPoint(new Point((int) (60 + p[0] * esc), (int) (60 + (gh - p[1]) * esc)));
        }
    }

    /** Abre una expresión regular, la convierte en JFLAP (Convert to NFA → Do All → Export) y devuelve el AFN. */
    static gui.environment.EnvironmentFrame afnDeER(File jff) throws Exception {
        gui.environment.EnvironmentFrame r = abrir(jff, 0, 0, W, H);
        Set<gui.environment.EnvironmentFrame> antes = new HashSet<>(Arrays.asList(gui.environment.Universe.frames()));
        SwingUtilities.invokeAndWait(() -> new gui.action.REToFSAAction((gui.environment.RegularEnvironment) r.getEnvironment())
                .actionPerformed(new java.awt.event.ActionEvent(r, 0, "")));
        esperar(600);
        for (String t : new String[]{"Do All", "Export"}) {
            JButton b = buscar(r.getContentPane(), JButton.class, x -> t.equals(x.getText()));
            if (b == null) throw new IllegalStateException("no se encontró " + t);
            SwingUtilities.invokeAndWait(b::doClick);
            esperar(600);
            cerrarDialogos();
        }
        for (gui.environment.EnvironmentFrame g : gui.environment.Universe.frames())
            if (!antes.contains(g)) {
                disponer((automata.Automaton) g.getEnvironment().getObject(), W * 3 / 5, H - 120);
                SwingUtilities.invokeAndWait(r::dispose); gui.environment.Universe.unregisterFrame(r); return g; }
        throw new IllegalStateException("JFLAP no exportó el AFN");
    }

    static void cerrarDialogos() {
        for (Window w : Window.getWindows()) if (w instanceof JDialog && w.isShowing()) w.dispose();
    }

    static JDialog esperarDialogo(int ms) {
        long fin = System.currentTimeMillis() + ms;
        while (System.currentTimeMillis() < fin) {
            for (Window w : Window.getWindows())
                if (w instanceof JDialog && w.isShowing()) return (JDialog) w;
            esperar(100);
        }
        return null;
    }
}
