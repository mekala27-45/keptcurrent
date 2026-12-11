package lab.keptcurrent.remit;

import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.Serializable;

/** A serializable type the checkpoint never writes. Reading one back records that it was built. */
public class SerialMarker implements Serializable {
    private static final long serialVersionUID = 1L;
    static volatile boolean built;

    private void readObject(ObjectInputStream in) throws IOException, ClassNotFoundException {
        in.defaultReadObject();
        built = true;
    }
}
