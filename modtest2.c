/* Sharper: mod p, is there a solution with a,b,c ALL nonzero?
   If NO -> p must divide at least one edge. That IS the theorem behind
   the "one edge divisible by 5 / 7 / 11 / 19" rules. Rederiving from scratch. */
#include <stdio.h>
#include <stdlib.h>
int main(void){
    printf("%5s | %-26s | witness\n","p","result");
    printf("------|----------------------------|--------------\n");
    for(int p=3;p<=400;p++){
        int isp=1; for(int d=2;d*d<=p;d++) if(p%d==0){isp=0;break;}
        if(!isp) continue;
        char *sq=calloc(p,1);
        for(int x=0;x<p;x++) sq[(x*(long long)x)%p]=1;
        int found=0,fa=0,fb=0,fc=0;
        for(int a=1;a<p&&!found;a++)for(int b=1;b<p&&!found;b++){
            if(!sq[(a*a+b*b)%p]) continue;
            for(int c=1;c<p;c++){
                if(!sq[(a*a+c*c)%p]) continue;
                if(!sq[(b*b+c*c)%p]) continue;
                if(!sq[(a*a+b*b+c*c)%p]) continue;
                found=1;fa=a;fb=b;fc=c;break;
            }
        }
        if(!found) printf("%5d | %-26s | none\n",p,"** p DIVIDES AN EDGE **");
        free(sq);
    }
    printf("\n(primes not listed admit all-nonzero solutions: they constrain nothing)\n");
    return 0;
}
