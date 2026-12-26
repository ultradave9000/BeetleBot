
#from smbus2 import SMBus # i2c (low level for communication with I2CTarget on Servo 2040)

# ===========================================================================
# Servo2040 Class
# ===========================================================================

# v1.1
# 28 Nov 26

class Servo2040:
# need some error handling here in case 2040 isn't running?

    def __init__(self, bus, address, num_servos, reg_start, reg_enable_mask, reg_status, reg_version):
        self.bus = bus
        self.address = address
        self.num_servos = num_servos # this is a bit redundant, code is really designed around having 18 anyway.
        self.reg_start = reg_start
        self.reg_enable_mask = reg_enable_mask
        self.reg_status = reg_status
        self.reg_version = reg_version

    def close(self):
        self.bus.close()

    def convert_angle(self, angle):
        # Convert angle from -90 to 90, to 0 to 180, and convert to integer
        
        if angle < -90:
            angle = -90

        if angle > 90:
            angle = 90

        angle = angle + 90
        
        return(round(angle))

    def set_servo(self, servo, angle):
        """
        Set one servo.

        servo: 0-17
        angle: -90 to +90 degrees
        """

        if servo < 0 or servo >= self.num_servos:
            raise ValueError("Servo must be 0-17")

        value = self.convert_angle(angle)

        self.bus.write_i2c_block_data(
            self.address,
            self.reg_start + servo,
            [value]
        )

    def set_servos(self, angles):
        """
        Set multiple/all servos.

        angles must contain between 1 and 18 values.
        """

        if len(angles) > self.num_servos:
            raise ValueError("Maximum 18 servo values")

        values = []

        for angle in angles:
            values.append(self.convert_angle(angle))

        self.bus.write_i2c_block_data(
            self.address,
            self.reg_start,
            values
        )

    def set_all(self, angle):
        """
        Set all 18 servos to the same angle.
        """

        self.set_servos([angle] * self.num_servos)

    def enable(self, servo):
        """
        Enable one servo.
        """

        if servo < 0 or servo >= self.num_servos:
            raise ValueError("Servo must be 0-17")

        mask = self.get_enable_mask()

        mask |= 1 << servo

        self.set_enable_mask(mask)

    def disable(self, servo):
        """
        Disable one servo.
        """

        if servo < 0 or servo >= self.num_servos:
            raise ValueError("Servo must be 0-17")

        mask = self.get_enable_mask()

        mask &= ~(1 << servo)

        self.set_enable_mask(mask)

    def enable_all(self):
        """
        Enable all 18 servos.
        """

        self.set_enable_mask((1 << self.num_servos) - 1)

    def disable_all(self):
        """
        Disable all 18 servos.
        """

        self.set_enable_mask(0)

    def set_enable_mask(self, mask):
        """
        Set the complete 18-bit enable mask.
        (The enable mask is 3 bytes comprising 18 bits (with 6 left over), where 1 represents the servo being enabled, 0 = not)
        """

        mask &= (1 << self.num_servos) - 1

        data = [
            mask & 0xFF,
            (mask >> 8) & 0xFF,
            (mask >> 16) & 0xFF
        ]

        self.bus.write_i2c_block_data(
            self.address,
            self.reg_enable_mask,
            data
        )

    def get_enable_mask(self):
        """
        Read the 18-bit enable mask.
        """

        data = self.bus.read_i2c_block_data(
            self.address,
            self.reg_enable_mask,
            3
        )

        return (
            data[0]
            | (data[1] << 8)
            | (data[2] << 16)
        )

    def get_servo(self, servo):
        """
        Read back one servo's position.

        Returns angle from -90 to +90 degrees.
        """

        if servo < 0 or servo >= self.num_servos:
            raise ValueError("Servo must be 0-17")

        data = self.bus.read_i2c_block_data(
            self.address,
            self.reg_start + servo,
            1
        )

        return data[0] - 90

    def get_all_servos(self):
        """
        Read back all 18 servo positions.
        """

        data = self.bus.read_i2c_block_data(
            self.address,
            self.reg_start,
            self.num_servos
        )

        return [value - 90 for value in data]

    def get_status(self):
        """
        Read target status byte.
        """

        return self.bus.read_byte_data(
            self.address,
            self.reg_status
        )

    def get_version(self):
        """
        Read protocol version.
        """

        return self.bus.read_byte_data(
            self.address,
            self.reg_version
        )
