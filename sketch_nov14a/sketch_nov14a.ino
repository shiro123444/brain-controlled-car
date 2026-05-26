
#define BAUDRATE 9600

#define MLPinDir 4
#define MLPinSpeed 5
#define MRPinDir 7
#define MRPinSpeed 6

#define Buzzer  2
#define LED 3


char val;
char a="";

void setup() {
  Serial.begin(BAUDRATE);
   
  pinMode(MLPinDir, OUTPUT);
  pinMode(MLPinSpeed, OUTPUT);
  pinMode(MRPinDir, OUTPUT);
  pinMode(MRPinSpeed, OUTPUT);
  pinMode(LED, OUTPUT);
  pinMode(Buzzer, OUTPUT);
     
 
}


           
//主循环
void loop() {

  char O;
  Serial.print(O);
  
  
  while(!Serial.available());
  O = Serial.read();

  if(O == '1'){//后退
    setMotor(-150, -150);
    delay(500);
    setMotor(0, 0);
  }

  else if(O == '2'){//前进
    setMotor(150, 150);
    delay(500);
    setMotor(0, 0);
    
  }
 
  else if(O == '3'){//右转90
    setMotor(-150, 150);
    delay(400);
    setMotor(0, 0);
  }
  else if(O == '4'){//左转90
    
   setMotor(150, -150);
   delay(400);
   setMotor(0, 0);
  }

   
  
  else if(O == '5'){//灯亮
    
    digitalWrite(LED,HIGH);
    delay(1000);
    
    digitalWrite(LED,LOW);
      
  }

      
  else if(O == '6'){//喇叭响

    digitalWrite(Buzzer,HIGH);
    delay(1000);
    
    digitalWrite(Buzzer,LOW);
    
      }
  else if(O == '7'){//停止

      setMotor(0, 0);
  }
     
}

void setMotor(int mlSpeed, int mrSpeed) {
  if (mlSpeed > 0) {
    digitalWrite(MLPinDir, LOW);
    analogWrite(MLPinSpeed, mlSpeed);
  } else if (mlSpeed < 0) {
    digitalWrite(MLPinDir, HIGH);
    analogWrite(MLPinSpeed, abs(mlSpeed));
  } else {
    analogWrite(MLPinSpeed, mlSpeed);
  }
  if (mrSpeed > 0) {
    digitalWrite(MRPinDir, LOW);
    analogWrite(MRPinSpeed, mrSpeed);
  } else if (mrSpeed < 0) {
    digitalWrite(MRPinDir, HIGH);
    analogWrite(MRPinSpeed, abs(mrSpeed));
  } else {
    analogWrite(MRPinSpeed, mrSpeed);
  }
}
