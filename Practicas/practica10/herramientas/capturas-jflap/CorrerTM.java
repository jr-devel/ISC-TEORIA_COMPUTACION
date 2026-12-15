import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Corre máquinas de Turing con el simulador de JFLAP 7.1, sin ventanas.
 *  Entrada (una línea por corrida, separada por tabuladores): ruta.jff  cinta1|cinta2|...  límite
 *  Salida: ruta  entrada  resultado(acepta|rechaza|inconcluso|nodeterminista)  pasos  estado  cinta1|cinta2|... (cabeza marcada con [ ]) */
public class CorrerTM {
    public static void main(String[] a) throws Exception {
        BufferedReader in = new BufferedReader(new InputStreamReader(new FileInputStream(a[0]), StandardCharsets.UTF_8));
        PrintWriter out = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[1]), StandardCharsets.UTF_8), true);
        Map<String, automata.Automaton> cache = new HashMap<>();
        String linea;
        while ((linea = in.readLine()) != null) {
            if (linea.isBlank()) continue;
            String[] p = linea.split("\t", -1);
            automata.Automaton m = cache.get(p[0]);
            if (m == null) {
                m = (automata.Automaton) new file.XMLCodec().decode(new File(p[0]), null);
                cache.put(p[0], m);
            }
            int n = ((automata.turing.TuringMachine) m).tapes();
            String[] cs = p[1].split("\\|", -1);
            String[] todas = new String[n];
            for (int i = 0; i < n; i++) todas[i] = i < cs.length ? cs[i] : "";
            long limite = Long.parseLong(p[2]);
            automata.turing.TMSimulator sim = new automata.turing.TMSimulator(m);
            List<automata.Configuration> act = new ArrayList<>(Arrays.asList(sim.getInitialConfigurations(todas)));
            String res = "inconcluso"; long pasos = 0; automata.Configuration ult = act.get(0);
            while (true) {
                boolean fin = false;
                for (automata.Configuration c : act) if (c.isAccept()) { res = "acepta"; ult = c; fin = true; break; }
                if (fin) break;
                if (pasos >= limite) break;
                List<automata.Configuration> sig = new ArrayList<>();
                for (automata.Configuration c : act) {
                    List<automata.Configuration> s = new ArrayList<>(sim.stepConfiguration(c));
                    // JFLAP devuelve la configuración detenida marcada como «halted»: no cuenta como paso
                    s.removeIf(x -> ((automata.turing.TMConfiguration) x).isHalted());
                    if (s.isEmpty()) ult = c;
                    sig.addAll(s);
                }
                if (sig.isEmpty()) { res = "rechaza"; break; }
                // JFLAP 7.1 repite cada configuración siguiente una vez por cinta: se quitan las copias idénticas
                Map<String, automata.Configuration> unicas = new LinkedHashMap<>();
                for (automata.Configuration c : sig) unicas.putIfAbsent(c.toString(), c);
                sig = new ArrayList<>(unicas.values());
                if (sig.size() > 1) res = "nodeterminista";
                act = sig; pasos++; ult = act.get(0);
                if (res.equals("nodeterminista")) break;
            }
            StringBuilder t = new StringBuilder();
            automata.turing.Tape[] tapes = ((automata.turing.TMConfiguration) ult).getTapes();
            for (int i = 0; i < tapes.length; i++) {
                if (i > 0) t.append('|');
                String c = tapes[i].getContents(); int h = tapes[i].getTapeHead();
                if (c.length() > 20000) { t.append("…(").append(c.length()).append(" celdas)"); continue; }
                t.append(c.substring(0, Math.min(h, c.length()))).append('[').append(h < c.length() ? c.charAt(h) : ' ').append(']')
                 .append(h + 1 < c.length() ? c.substring(h + 1) : "");
            }
            out.println(p[0] + "\t" + p[1] + "\t" + res + "\t" + pasos + "\t" + ult.getCurrentState().getName() + "\t" + t);
        }
        out.close();
        System.exit(0);
    }
}
