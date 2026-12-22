{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 128
  firstDigitCode = 48
  wordCount = 5
  checkpointStep = 250000
  halfStep = 125000
  entriesPerRow = 10
  valueChars = 41
  entryChars = 82
  baseRadix = 89'u64
  casePrefix = "Case "
  baseAlphabet = "!$%&()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_abcdefghijklmnopqrstuvwxyz{|}~"
  checkpointRows: array[40, string] = [
    r"h[g!Fy8o3i!VAR!4?eaDtB[nJ.7:!3?FZxK<|U>~4JHVBiuC^=Y,JEswF&|c<WR3Vo:RmC1Ct$Iz0SSrE?M+&whcDgr6!b/0:yGep41dvO/@A]02.?H@d:0C3SJ:LG_ztnNPBzHBT,lz4-W>2OF6Gxc9io$gMSU*O,l,EN:4;D+6-723X6r?yIEr$2ba@lHL!30ChLfp:4G.(f1h+yDqKe(kzlwhF~1]hVSA<Y$qxu/N=5W0J+[G)iSCpQw2L]~nx{M_p([vyoq!U,wTZqS@d+AdAefhbnMe*/<Hjk?ipEtDDphUFtfb5_g.%BbV+Bby:m%UAYz}5fJFS2ahFIn;~Bo?wZED5I+5;+;,>dj5-yoW43bjVJ~oI7>Ka,~,NX(2AkqW?kRf-M@{(n8S&s+Mg,x(bhJ>+OUk~xCut/G$^D]:fD4u$YzI|OdZB{RLxq:fWmq;q@GslUzi]HmG[p3liEr@-Q/so$k^[dBD@j{u77Ee3xx?NOuvRllo8tvc~R<D;wn,*B-nL:;1kW)x7.5/l,VV~2E}[MVb[jGsBE0rAQyxA{8PP=~tn**cQO0@hTVl>}g?{HMw0kW_zlUl%aQb<9?lo84;a<ZFiO)5.6W?X5/-&S5EP*TRe6tk4trEC;f+9.wi%Rh)eJ.2<G=MS/!,87D<i{PDtXId[>cIEDXG7kRORxP0HbJ}K-?VU)@rBa]yh-}<,s/M)f;63mE1jeb.qXtOdx|Whq)c.pD<RS0.h+e:;V=ST$xz7zJ8T5wBK?VOZ4&PPYLpI%kIxwZ+6>uUMG3|Xy(D4kiM_i^YIz1}H!ZWsemmzPDb",
    r"Sep!BxPNGf;xd&7+VL6aM8jFk)~qphR1h,brT!tfF.n3W!i!-S?|p>CRzzcrpyt,76${=(sVhW$]S4Xc=JAzYs~}Hu2%]vT6^Nk7]OP+U)FFS-1kmy+QCSwa+K>7Vtn*PVI~]hvnI_!^RLvYv5^L?.m|hCtFMF4}z>hDTkTBeTF$-/KmEA5Xr8cmYDpw*)z_qJ*D.2vc.:?34V/[sY;iD$2S(wiUI^JFI4mU:&YOFwldktS+uDo-65V|J@idE6Jy%*GqZ~%?z]{hhFl8PWicQs7DqAYUI./Gm@/zNfb)d1o4v@.{rGsU)iU=:V4f=YK,_Y*//3J+0PiJxj.LHF4Y8>=hk1RE/O(g4!g<Tsz;sO.vkS?7?X(U+jb[fxuLGrO/kqe<AZx=_mwS.E(iq|xP&eH,-?/~A%q.mE~D<satUCrg6UUm@y;mYX+m;{&(3b|Lc9?09|eA}k*IS)5o3dcow<8KOmu==;AQ>:<uazg{&+68>2d+QpI&6$,S!9f;^pLxR)umQz,h^v<q4qB&]H>^b:Ung3[6JciEORA6rL$2?2zhC+E8UlKa1aM9?4@-h3+b3b3]@uf}~{!a{.Wy%|W_}9}(b4)]{^2J&YQ4;8~FPAT]j0Px$l84,W!g{v)~zk27,lZ!>!654/-eq:1,*?RP6)fbdbkKNXXOrh^/t(*U<6+i.mO^8g%!Ip=,TW<v|8JpM:lY>>~N,x=zx8(Ut~1B,NQO!OrmQN:W[fJu$!nrX}0kf>cykL},FcFl7R)~k;(*DoVcuo&*cSwa%vP$gsMmFBR<f9[EA@@I!tFf*x-mQgtKe~Z&j-M:",
    r"-+&Job0kF2qvt~/+A[!~QO)SJbUPzo_-aHNqL~=KCD3(f[*YlaN;L}9u?Gl)f8Q:8m+h_-_Su[5iXxVbOJ%4ih(rPgg1Zg%eMJ!Wss%46j<BWP:l%MGlpI?x8;K:hV)5d~O&{0$Xabzb-4W_V!bY(V!V4mUwoC5C;a{OWZw.R&9S0ZB)vU^kaQO5><u/It4.p(:[g&+}1wj>1Ce%!{b,WI$!L1Ht<W/nk.@oTq/,eC!2|m9nVF:]AZR&!bp:{h8akrt5z(%o3I%Vv;EMlje>,G>gIRgc~<|:k6&N74))TM]dXF.e5ddhPa9c-Jm(|34pTS_!GJe}[60.0Z%jF+$,ry?$HU,,UMkUonhP]I[wf(Scb^/20T$0Zrv.:dwKR,(cuPGZIDS98lRBVN98;uJH|Krx,jBSLx7Tdo>IP04Ut]_L&p%aUfPm[ArgC-Y4Q}b13GmH&Z?hwKe!riu/Ob.3^S;;]R+)YR<.Xgj?NR-5+gho)D[|&bw?PRCQxGV54z?W}H4VdeRaLsE{Ap.2NPlD<5qtZ<SP1aYMbLjV!t_1D_Ze=btEGKD5{nkjFN{;c1!5ba33(F6n1xH-C&L0Hc5tEk5lT*GoO=Zm?^~8br]H@z~A:Qsm.y4plG}$Wim;JctOJ9~[5H/-<!&}q,ivYmnxyH!/n$0c4SqD!UeTkL}cc@>]!Hpumb{g:luIy)85umq-<WHJCZDd3z9fBhvEzLPUwueC=AxRDB,<j1&Je$kUc^n6%8j2v(kVpqZcATzZa0G5{6(>/^F$;9%B:_1oG{hjb?65>$;DY]=JE:=U~rO}J=*}&TD5Nv@c",
    r"h&w)Y;Y%xNnw+Q0Gu_pCzr3060]|v5f&ehA*O4:(VFC/v]qoLNpnkUZQcq:h%Kv2aQzIgk|_l+TAC)UF-[0,t}oE0A[{4Nr5Hupat(>{~FDv(zIu]auz:,&@l^U,JuDm?WM;}xZu^Pc*F:*JmAP-oxcK>6A-@tw2%zYP7b>F.Rg;fRc:Z5z9pnmF,%?3</GMzqqxYtr]o9.*(ZcFGdrRc+LJ.]ZM:5ack~QYgQJDuQBT*4e3!]IL^];x>mGc]up>9Or&SitZP3(g>e.7]_thv&hVV3=7upt3|][ZhY5l]vZUWM5@46KiXH-8vAQFkb%P$WQBtc1|QD$X{kTh!PN*wyjzgL0^Kmww?_$:4fe@=S01Jwou^40F=F-Xfdiy&*/.Eh&jGrbQ,<130p9{%5-sC9FWjQ]4:;T3,nv!RnFYgKZJoh;3s.}R{?O-2B|D?FQv-R]gTA13bD11n=m%%.R=E<K%3mbpbj}lI8E<%i}dN%0!:OuIo6Hr+L9lYjR4dKZ!9%nlAFxVVvOY?IC8?!d$6AOj(rUN!|/<P$LmQU9f1ixii<Mi<UI+yB*<FX>>Od_<iq$sXhMK:G/8&t-b4OH_S%hU0++M+E-Q)E$m^E=fu7P;B^!$o@GcZYQCW{oSD]I=4qN7=vH^o*Ichs{iK/G*bwJFS[j_cBW{k6BXX%}0irY5+N)S/un-V>|.(JSG~^dJ$&WP5+^vi?>*}oY2crV[^rqLJXH9_.s~FJ$rL:Y8Mp^:X)%(Hew[uXDm31{J=GZGZAxo*)orl^>Or9{[{Jmz[8!fRb3v6^JMs]rDMf{1br~;$9V=Ds%[",
    r"M>6-uaN9=8eq/%^Y$%3lr|+93%colk_jxOk*LCM.0)O|R?2M]dNY+wmOnJ+rTU,+-TSt%02)B=?Xzw~(ApdO5ODTWQ:%Kzx50R,H[$C%^bA?PuW{<LPylA00i4g07$>{pxB!,Lq4GoK$_6{7_Q?MP%HbO[cs/B|PCiP^c<@rDqjNez54L58f1+TU)DcJ16J6!|hm<]<6$|79N4})oZc^o]n2S$ca^OVq?fl>sn2>P*.TlJ.Yv;s%vH>(yZBs,3nY2H:,qm;cuT2FUyOo*qw?|vsMOC3zHo9eia*NF!525mvvvv];/!z|%*3u([J=_AAWAbudClv>N7|9O6U,ThTJ:cEb-4-+4HF;w%^u$[,U,fc{xl]>1COoo![4l7e^%p_A.]{rQP@)ZT(EgxD{Eq.]qX09gd47+A~0Ap)/$01?OOz|x>RPW+cSm?4L[?p(rs{2QsX7>:<G.DvK9svFT20z($_hkU,+]EwJRCt;WC,1g]PK4%:{^,xvKn}]?j^zJ(.W!Mbz/8%fH+;v@=[ytfK)=2~I0>^F<a&FngH;O)F6|^yq<sa<K9hYl:PmZ^}19>e@3JAE3{r:;&]CsO^jxNr^gtlsmdfu$;CMAsZlvQ^OL94uK|oY:$1Hq_Xo@jiw&A}GH6|_$4-vx91G&V5dD;j8Tm;(Yi~K7VVZX,QIE*ADY5RYMP&^VP|$;@q1v1OR;m=+&5_JXa]<GrGoHlqC?_Q)LZfiq3m4u:P)F6_6qj!S_@0_460seIkT$}3scNeXB%I(yiA&/H!>e;AB:UbI<{n%$fq=y!DbdUA1ak?z^EF/~GFd>an&M4-_",
    r"4NI3HKTC(0/;if/1q}Vea;?0[2HM-8@,ck?]l=eixE66]VxK(BC0Ou*@:Xh)V0=FQK<WFW0P5]y/M:Ze{Q@>i$=6!Tqz:a<gV]!ON5uOE1,t]eqvMKZmv7(_4Myfn;Q^$]6.B1Kow6}fy(-S0V1DFYb{J&Aa8HL{QYqT-{.nA*|g0SgWnn-c0bk]plC%.&>yA80ykJAZ~NLwN*Z:|w0%N:WeeH9P!m(QMvV(*8r!uOg64H%i%o?w2l=YhB[F,2R&>R>xL>sP9}5Jh9I9G[{ZR0N!3S+N3R$Uzgr8B[w!Kh$]gdGk0$n-~V36+)wU[<f,|TucQOqkW.lM}Ed.f[U38L{/cUDz7n^~fV]?2V44q/g+TN_v+)Tm/MVZrb%dV%(2W?Xl/]dWGBi/YjKQ};Xyq3&&eA6/C125XtfU5dOHRj>O?TO2nlY^d8S.7[>,3<os;yxAmSPlt?%,5g54F?n9jY>Kl7@bLqu1XRWDE-k|*65+/5w1DOM:}PP=xcS/SG;&t(H7m}dxFOR%;syS:m7Ft5gUWTQ:iFHh{{M%KqT,bc7Jpuk|O9}@l8iIBcIra|!F:BUqj<^Lg1DTH>]mi58>80s_0a+Q&OVI(0bU*QrA&}j9yCQ2:-kn[4Se/Q2pc<q7wV-=Mu|N%x3.![w+S+]]o@7Ty/!+6Igt]ot0/,]So,ft{(KVVWj4F-WroJ5PZ3<h.icCn6Se9Rr@/8G2dGc:zi8^dv^3gCCr4Y[^LIn9A^y4F/f9sbZh%ce:oF/]F[,5ELt<B(d:d?92!RzXJoYZ,16+XrV.i=XnDf&]_?]>Q(7KKbvQsx<:",
    r"A}.+e=WqOa}%Ktu^q{P_b+}p;7hR=7|,whcAuP0w]dUT/.vl!Ih*IMW+{eMcv^<c^z^1*=G7;lB},|E4<dC^es;<pm^,%&Gpmeot&N(+R)4]&Rj>$2//a,oZ>_f9fz=?UTERuO5oW>4y<OEX+ak~}SpS!D7;DS^B8CJa4007,j9cy)2)H!r8$^%rEvJsjlC-JvviD%~5E),_$G5|Y9o*H%m]JPwE*6~<8(RFW,9!Qc1LJ%Akh+Jahj?4xF)%?%XDK:___g-~r0KFnFZ1cg+@i0-<iuczmDJ:z5mUyTeAygu=8VSe6_$ZlLM,EKC5:+!:F1X:VMc.6?x@oUJ?@)=@I-)^FA(zar-1;_e&]=jTTvAn.eqR*]b0EGWO1t4hL]h^meAWwv(d{4!>6ptHR^]2wXhcFnEy9+[?VR:D<fK-Yk%9?Y&gF>G*..Zo-,:H3IflBvZXtL.+09YSvBdQqIWze,Bi23xU155iLDM^Yp.wn>~$(}~y@T}Q)g.6ZLjh28sc{]w:17_.egKa|58JDnT(RQQV&)2G}N|Y+(:oG9R2C&6i0?q/VHl{Ih&Bo&GIp-=YrTTRciiy(mYV<E)0me0Cahhw}|}6EIDDM_WC6[(P$a7-(d(HD*9:?CRM-}13sy2W~I0Mte3w;a%+gtm8>hUJBE)EL,K)h$@jG|ln3D5o(-;[qHR}bZ:1_<m~c=6(gNY6C%|hhOOrjAk^nzPZ+/[%A9dIPsvy~_.U1:(NboE/@v5u}tlk&b-(L%,Vc^yb~^IYl~;Vv}EBvi03rX;[sI7SZ&^%2>5{F^k)ArZ7g~!{H9xvR-G/lEd<",
    r"+Z[in){}Fr2x8GGmk}Ez211%/_;TR,@q1<9zv1k=&]sm_@q][5GJD-=A4-?)B+??6:y6==JHMxsx6/Z[}CO~lpnS)a]b*h*j_G?fny/bE>zY+^3TW|LC@jOf@InPn-bM^Mz-bPv1Q?il?JmGZdrpg@4Y:+k_31s7[-OW,]_cgeN}Ai][5/@EP.UTY>RGin@:%q!<[Nzd]/Ee?TKURMFqq}4s%>raH&vduI9]Qp0Xgnc7YtuQe^G*r@;.t=JJ80npb>(}Lnr$(&/jh!kP;HDsPNdRX^VJxf6cq5S$q70>B}3~WH5&AXg?R?@JN:$&zKXY>YD!~lD4/v(spF2x@e&1&a2~/WMx-nRX$+.ytF_w>4OWO2<d{OC;-o(aG7*|XO7r[wYiT5k8i:&(a;lB:o/{fx@1DZA}(8;K|!bP~gGhK%(Ry057MXop?<@b(dMqOan2!/bMo_w>G&Yp>c3h)56vH.,fT!9Z5;]1}gu$Zf:T8CSgaQNB%V@FjOF6U+:FqE5c}QnG}{oM63h[G9>gOVQ9JRCx<L{hSiRh,R!I&V+EH4F/O!|<gYeWOI8uBL~POZ334d{p3o>?4vPBJjScYR4G&1LGZVT&T?%zmbiZTLYI?+H.j[kq((V!g3BdpU+k{]oGVUv$-I0,|xDR*K:<GHzy89]5fOxr^k/_/p98luO8:N%i0_pk5~Gh08iz4OOCdfRWrk)UD^&?JJ^@&KY-!GA~T,gBhV8*iqZ.m^&Fl+cZ_v?1BNG[jz_rROL<4p*y%AHQr2OGi=wXRC)-scG6$lqPi!c|c-tE(^C%ZvR,,WrM/db}/2F.Ttq/",
    r"Xn^(omd_G<e~jcVt=v=(5,@thCnN<fR{ms6JWjh@)Buk~Yj2|7j~>dZoWq~yrV1KF=o:!0AhlBkS[p9gz$...zF;e=;{[jSTI9D.=|{rxPqJD,lWmdwQ-5*FoaJHzD:;o7P?@-jw2%O_>fuyVExNBk@u<<yE6KRkon8U?j[?g[/i;8]^euZ6F.];gc9q&u{$&|9&UHQI6<I!~fAK?Xr7|_Db7Rhi)9Bfq]wj:F:$7HK-Ak[pbO2(Kj;X4w:f8%L|rgn<1%[i3qHa@Q>yseLez$[;MBN&-@qdvo5~~Y/g5I<N,OC0n$Vv-zISgC}9LCcEKz;8~[q@?}]c2?~jPTa@l)/K>SF^:rlmZG,%A_o9|EdIi,L%zH0ltMuRZpvVM045L$)9,6e}7NBn4PU9_4&8fKS@.$T?SCAw5)6{&rOa(WV8l!S@N$%1Hs3:9Hi(6Q_C?g(UAGzqGm^Lhe26+e]~+mr_%69]1=/[)U6s(+A}50!)3?zm0k?IED&}64CF7_WsHo,F|PGXu<?O<Px}MjEW]9e{i[bkl;E*3euRT7qYdBKon:[;Dzy@Pa<a*%U/QZ--aR54&}X;=K{1:TM[96>sfxY%E;{s8[v&bXys!~H$P9I]{XZ&yh<hHwhAPP8&O^KpBTDY3A~P~Gbv&N+(aqR}ieJw]3aoWlz%8d0I1maSikhqeEm?n]gQlyjP.:-;D>/8MxgpSiYcG|kF%s1=]lI-nt8?!kc%|946.&Fb[g&Fh9Hcvl_=mCet^Uf)ED;Ovxt?%{-=_%PJ~f:IMf&CD?MIf2hM:s4MBKGrf+8&3qhP>|4{c+E1|hrU",
    r"L4@0NI97M.uG[3u^SS{;zHAmnPygh:.)?-$xyqogA-eZrIzi2,>rqNCbgxYJ7:_OgSW~t:_2>;OI0c4?ZJ7CvMT<;e+HNxXG?obV|^JTFB/L0./u1^BOoosVV[3C{mf]XiaVAbWAdM1OT>CeYlQ{$MF!V/^c}GB=X9&87-gEVsBpg<yWwOxSD]YeeTLk]:qQIXuV|~Vec$eIAZ&ymTt&-q*M+UhQ!y-Ut|gdq)-4SnB2!rV7BM88RS>UYjr8S8oJ?-;5~%?RVaPpQt(Ts]k%J_3Zxrb-n!bDXM&O(gN2AX+9NckWR>/lMf<*]k^9Lvc.*!LqT{F8LI<HK2pnLtn[-o1tA_bjPK)sb_4YojGTO~CpI57-CTA.,nL%d~v}pAPaC!@y!EU.%I*e>&z(.eoFQ_O*5ofwD-EfQIVhAc$6thxxroRpMp%+EEZ9vd;UdxB?wCdJ%Dp?^8o)7&H!9&]zBY,b&uU<MiM)c&kp~s@r=fx0XM~8{3gVJ_5M4EDx}B-Rc{j~MX8l+O}W0;:I,e[K.:fN=w(|j-/g$0>M*?CLNjRXvzHS81sKR.!L?D.nR~;{1ZAXy0WI1<g,ZJcQ+IAJbq]{[Lxd/?dlR{N!urKP&h_*HkGsInWOb%}Fok>|d7Wcc$)3GraHcjH!>,ZNJwALxx!wIKFfJsG*,BSSyPg,@Qj(}EGD<B^Kc{+08SVwiEdn-8eSU0b~99X9Th1)xrMka+)cx1axLo8T*,T)2!jI+46h47kLEg:KL;MM_yRz:E%.Ui+iqv~-iSr4JF1t$)/h()l281r:QCn2u89X]El>x3d,Kc&67fDd",
    r"CStHQ&UhGjm</YN.tMel-g:?o>FCD[k&][]&p/=oQMo*Jk/<ON6<*T1_D4Xh8VmWsBt13JIDI7gme1pCcvF[Ect93{*en)p??q_qj7y8^pYv0f.3!&|u;[~$Pg9FYPDO@7u5iAgCscAC~imRrpA+UTEFvU|:Ut1G7JS8EW9+Grm6vCGY~@zo8,4r{<$5vwZz_Qe^4.f;7}{*3)aY=,R^PrxuWaCi,Zs1U}[sl+hH/1J)gd_B$6KzRn]EcW]_<cK:--5^yfWNc&iD42Oyet*sBo.Yr4ewohCbLNAE{SW^-P6-fcT^ki5{y2vV<(gk923v?P*Q&zNZRoXqQS5S*=2%h-<x43YVU$X=J3U@YRL1?LIDPg<[U=|:{%B3)gh6o2Nhq9$f|UQKXul~};8s)}BbA7A^7P2,<vonmT_9XUJ%YV]G/IYnxmFnRvfTRpiKM$$mp46-7BOcl/k0{Z|SCthnY*|M&DBtso?m>WBOZAHsxpiQFcw/5w$VmKP_4Z{mgm-B;!yJ$EZ4UMw+BWn,iJ6K.AWRRU|{/|mf$DKTK+VklE]~eo9bChy3IU8zB}BnhoZq&xo+M*1zXhbe@PNmz:BzGe_o@l7F$x{C3b_-wwj=bDY:RE;H+XPB.r29u>a*Vu&8:il;BCj=u=->K4kOU=JC1XiY^gFIT9uMTo}4aI=.DdkuGm__<J{O.2sy)_r^/tc<b^VM:&0]?KL2j-=e/Nm9Dw*-dl6aD@_|-Xh*pCKH$R}v{9+:rt8{>x]{NYh2Q/b_)&S%P5PUOA.4@K}^~|bQM++.>zo:T-^%LoU*8,-hazjg[q-!&9@d",
    r"$7Ts>0<=c~Tv7!,OB<.e{Jg(ULQ@Fj!55QV$8WX?X0H>@=4N1WkE$u>OW<Hpfu5,/MN@=gC>keoyQ0+gSpG([(SG:kwG6TiHg0vWVh.W6_9S1BTF5YKvz%AN8gV6XU>l|4/&EUMBnBu4J4}Vh1buiu&evX6so2jkJ/9caE2fvBltI+)Cnk}ZXmn&%yB==/q)eU[fW3{IAeq82Q^]7mGQM$Mw_gU!>oE,$IGbzYu_:eoHCM_YdT4T)O(Kz73CB./-C4:GAPX?GNbg<[g>R|]dn]fw6p.MgRsWx1k=pE^Pp%F@D,V:_7M!Bb.B9&/nIpm9H^|)PzB5O{}__4T:t$D+n:[SugO]n$6TB}}ZKu*bv_$odQVN4/QD&a:|j^E~5dVt0Vi-P!:x555PsAjFk$]_9ioqagZSZaE5JG[rNEn:Td6:K?^T*Fn3u@E?i1ldZy)@{4@8&-LtSzT%6|u3K}$4(Z:e[|4nXR4Nt5G$rOlY)2{9[oVkliEsAR%F$@>3&@jbf(YjPI*HzqmaTa0Mo^(^_J+VW@0(2g2l(/E(2{sZ&_xMRM~+w~k&JuO}YVqt:aCr94$5]hkE>cU]Q7*yJl>Bd;!STK&GWzJE2VwQ8kNAu~SS0FSuDJLI_:k.sxV).KpH86?Pi4goJ?zW(F4b^MKEV([Y|fO{5XC3E.*AL%_o,Je*Fevo:V54R*wbPB=^{[(q*wob?9%!ymiY&x&nV?b*pi:_3Gr;BZ^0Y2C;x.-TM$1(_ISQ4m4{e3-]bNrtc<8hQ)+;xA>$9dHE^ZXQ[=Ih4{}-hi$b^C7Q]XBi*h;@Z?U$-R>q-OJt",
    r"8v)I0x*_}bDcCi1-kAG-L],/3vq8kw!b1gic}@}U&M8<s;1[(f6N|{79~1AzyFs/r+yD[X$f]<u[DXj7A0/7{|,qM>Ljd$PJVhY4-I:eSS4wD+t[pm;Rk&S&KWshjE:BS)Ak3a+,b~)I7638hNh]a>Ko1,8Y(Rd4A&!R[wca%YMqK}u,~T.i~|_|RW]5OF?:n0;9NisXBGI%^M>NStfMB|>/g,f.6Mx:fczIK/q<+o;t1WI*[Dbp15YBzKGY;4Zx/tWs[VaWpuG>JT@oOeXHIhKkCy!G5QX!N(%Bns<E4U_:*]Mt.[n-pf:l)1FKc/<Q..EBnx%ZEdUo8K*O3W%rXlr@*&^sV?91YwJ$8L1m!>Jq(Bg>,<<4&HX68]aQS)xu}j)@Bb7c+}Mn6wA8wr{u<R&hb,@4qh)>v(56&3Rv4D7B<K@V0,YTs%t3E7pyi(}*nSj4_06sS)=)aP}lKFUJ>]:yDITLs^[.|fTZ*j!OXN=qePo.qJr-G2|mHd%m&5z!m1zx5T^b)T>zt7fCa{4$pR~bIZiGg}]gefkNUzPDKCU_B6nA1>8%Aq)t&JY^5kN(^+;2G+Z/dQn3SV4/s6{0$b8?5_VIqi){%%@eI=([3BVMztQll,$V%u%43o2d+55v5mzS:,]+%T@FR-/DYt6Fe9@/T;c<,,KC1x8u:!n3cGi0vT5:}XH[x!W{9%C2PupmP[3&MpHl2QmC&gET3!G8UN9a{hFrmhOF^v4H&50zDp/7qDhgR]iMf</h:*C<$c2oXTi:$7LNSNJW>+6q-:w!Pmc,}0{!m>2LLh*!Pw-nZ14(=fB7Bq!L",
    r"a/=p.LkSW8%yQe1NzCLb$&Fh>_L}0E.EWV[!8k$7|=Zerfc,;)e8U0|YUo:G-^:?U=4>YQs~jNjxc,d[d]]EcE2hGkx(c<T4n@NhtY;/bHsxc8.Ti<k1z1q=7u![)siGek6/U|8<|n_W<NwYL.9;e%=AE*sD4C&GkqzlS1lxW4M?2I?x.!m(tA,-hGv~j79RYlTp-Dl4P[pL6C(5=-L*g,7d^u81mlsQE?.[@-wZ])_VZH$mjdWY<>VBeo>ezcFne~QKUB$]PF0g=:CH?tiArZj)%[1,~HYHzPXu_k=%gZ0~f!1;sMsYn47>HMcwxX8E;:s/q>+l>!stt)@=R*Ta$cM{}Tj9Z-Qw!;K(k4[}%XnWaQ,cd0XVBjYuqS0}*!}D4l*g|<!uB{KPQlJkV;~/:UiClLGRk%9foP7M:G1rJ1P+nl.!>H]+m(V3aB-yGM?+~4F*9$RTc%U@?ki:~+/,Uxt]i$!em8QrYw6h!6.c9w]aGMfSYW?dr$0pOrcg/HQKbdP;Dti?eGDrCK<Eabn=B=M[ZM_YgOyg4YS/f7BYO9^Vr0n)h^%Kh<f7O|Ir0H1p|pwK.~|F%Qo)joZ(8SI%/7XM$sg=fd^t=rL?&mO@by5S-pqY541x{@/FE1JZP^[rXhwLSu9^>U([G}_k3eQy{@!lDv5150=(,Rgh{j;8@Rzv7YS,L?u<nc.w::/)j5GkVMhAMd$%f-9BXQ&c*|gQCY]o6;%NI=cy0$KS:ZI&BAa8vxBQkJ9>~lsl<rOJ8.B+qMs?_Lp[k%}IEFA68lr{eLbH7E2]^c49k|C&AmSy[?2+)U^dYr,o",
    r"PIXH^XQC;G0!TtTE?[m?Zd[eDL%o;5a<fcoJLWEKBJ:BJOGFh]$|Ks%br-Q7pCLH<J)[??T8!hexFoSm|;_9Fs@Z/K|4,;N8)FM:7?w89~~1|$!V~5N_rT3m1LdA<%5[O?crM8Hn[A45pehpc0iVE;3cx:}(zUiJ.w[T%RCG~@%NyJAiNhAe.k]fj~HMB_,~er7NQjc[G]dWT@Oq[NOVZF[bF8E];YQK{>V~=udn0ggqchFxr@$pT,6b&ha+^5y8Aq.p?Ko^IoS!8GIe{;S_8E+DroNg}I|62glEs%xFcU:{@f7ed&KM8.|8yQ;EXOz4b)^oMO%u*BqQ!R&osHn6O=KLMZjP:KsZmTJ;Mq(g@<d2>w?Ii]0@}oA>(zIt5SgP;3&:8a/ku3U:2EzM05*MUU{/m~;pt4h3Fty|_u[-kP!(>{Tfq{P~W,_[0M~Gg1O^RpND-WBT[8.YX|E.y&b*.XQ/0[Vn.6)qZkF~I7X&W>{+L:sE[9nUCF3T*t;N,eArr6Cu?-Pg%<.~QV&&h|^&3O):T,}R8_nQlNg}PFiwd3(E?LO(g;Hg{|JDc3Q^i|$(~:2kU[cEp09JS3%o8>xMob1,5yhwf;1*KRWIhjn1fjLJq({{Ry&h^0I|wJ=]ssDV[e[TRyej+L0~SB1|*p{IB1}Hbz/pse6uCWd-fn_sii)H3S/&^yL?j8$G%?qbQBui5af2=>bGM*<a%5.?51c9.Q(4@Bb48OeenLI9eS[H}[Oam[tZZ::*t>961p<^IlJ,pG3^cHFz5/RaGd%iOT4!AK,PC0<(8SV!].Ak8K9)~)jeH/FrBSw?",
    r"*8^AOP,2j7yco</U+!4!<)Y.{@;m=L3B-Gg1i}cL>f/I$;/L+VlIfuUzQe/|tl?qlCL&!!b}e(u_6,wYr+BkaWPc!Sg;~iHy}wG,i|0JEuhK9rHShen/)D_f=0$TXV5RH[tDrPvwP0Ee:KOu:QN%2G/$EqH%pi%;nFMYB0$.3vCn1J<M6[YXpbU==cG=3pA{ln1u12b?mJ?,R-Vt0.{:OmCA52D?@3S3TukjX_VH*$GyTHDooP~ApxNtFX^PTGX|s,XN6kU3(@(kQ>.O7Ys%.mbGTcs)/-nftr@<5%_41rkm&4JPN4EtOr2,_ni_o@~aT_m*6M->N~N|M/F)U6)Gkk0$~fq3ssm]1VV[hhd)=4Gua@+eR0P^o}C!i))ESRBp]7PFD.zT(+}zF0cM7xkbJwoNdMg6!wR8sg|_BCSI3Fh^E>NPv3Heu&Z7B6I,[Fz2ORT?{Qlbr2P/>xR8rUP8~0|k28PoA~^Q4fgrRu~?x6$NC6vr9C<W{)(aaHx.0N_BM%-Nu%Q?sw]jS_s7NwRz(E/;6;~%,9KPFsMzT27IJ}<2;bLRco!Nr,-dz>ufe-F)9uzPwR9GNp/S__a~;JhS6s427Y_}>ec_mX$GPCn?fKSh|O<J;j8Khq]^Elyv9HV3VfQ-en0r</bLUm%9bLeal<JGJ+MB6vvbhs+yP.Yet3Ys|kb.rQ+(ZC{2RPiK5?m^DU98-F(1NX9EbT-j)[=-yp{4n2Y>Wve]PPTo(8e>g-c0]+_2}SF9fEdwK&7LbrG(T@H$@|:o?j@GN8MR:E:G}Jbq?I1?B[a2NGCnR>S;fdC2dt[R(avp",
    r"@:HN/x4[a3otj(s>)P+n@ucU8m%1.VR~FdwZxEPns[^g<oXvZCiv?Kj1Z]F[9l804!<+5RuVdS~R%h~;V::FraQ2b@+_i5z.PnUiIYM4&s5%enfqDTh]|G193@KggLi{z1p7:DfJyID)F=uz:h-C/zP+(@O>7-:C]R%{6DwodL,%JA@^__Lo=ke72%LIstW5t9-Cngx:dJ*Jwe<4biI3?+D{hZo_wJ?[QpUxH3xS*W@%5FaKy$%G|ueM*kK8flmjFrfrY{rLZNr|T*f@=~I4O|]CJo.Wf6p^-l}5syM0l:+^DrBGS7NM<DXHGE9li~=4onA%XK5RC7]~gK=z^}:J9@4X)A>$ZKP5g8lo)HqlSo93|4oFwc*ikx_7F>KbUI<H89q}(hb~ZgVV~L1iq,%mhEembnFmr]tp__f?K<j2/1|N6g9!45xU9*L1d4NJNPfd<X6_lYU?~hs|?k=m.Vek$qPo7{>nvf5r{iB;B4(NnrBo7Hh{+)WCm^V<r^FVacInd{[a}?v-{df9Jf1Ikmqx&H1@&Y!Mk2PNf[$Qn8B%A.;&urjRUuYs;A3QBQu(JZ5@GMsXOTG00<(q|GnyhCLqoOX/=!U4b/SHPl?0o3t8jyXgY1L5yH.Hr<Il]n?0A,B3t@p>,|Y-1$c9rDG0BY2v>sM!P@TW*[K1@J}m>=Qmyif@Ry/7t0]{S^X(aM]|Kix$rdm};IW2OmR){)aF5qVd*la<GOI<!/TgZ==^1a3pbKb|/FAbR/m!~$0E8hn8j}ro[6^1[WIlgNk%]cqQzrZCoLEh^3P}iLFVg*3?&zho0dPQ2jVz^3*b",
    r"PX7K1W,q9yP];a*Q{|/x1!0%@,I3_P!N0/a}SUVTmA]t>u3KZpYY5p|:MWp_f~AGT4$_F.88d-Rj;?bB3nC&COtdz5g|J*u9=U_|(/YZmxEWEZ$Ojl1!,hixo1,[xuCdlo,FsG4b$VjG!>pSlU-HaE~H[dnrOh.hbS8hH:<8&Q)IIRdI9Av-Z*_FsD8hJMY5_O6bdR3xw|[pq_t3rr7Bza;VtidHSsfhsNT~a;]DqV@wx<+=g]*g+q,u>,0MuXywGrtZtg0;4R!En[}lYT<bgv$8qC$]o.!=.@nGet0@.E>rOy*??>eXy-v|lWKPf:w93oEZcQ|UY&=Oj]NfN7T&?I)<]B,b!^jWvR<=KD=SSMO,ht.c,Jg1P90rs{8:=FLPb;ZzFwbesT${oM4X[7In?&JM!I3h!2,8W|S{|B/Vc:Z0S7J}cJqi&Ck!pl:t3O6L=3i/ACOAJti66M?lOu$cM;XG,!G0K1nkX,7wU&NyZtJDeSCl(piBFyPUcD[X@QR&gJBquOL^A9l*/:-1?ZGBT,:dLW0]J}9??52BFr0Pz)Qp+wy|1_vrO0x_w>bJ.7](H~^cjb+5Q*l9~5IP[sIi*s~VhQ&Gvgj;TuU:4,!&0Uu+PFX_0V4x2{}Y^RU)Oj3G&{,THLxBe$yAz$WHR,D+1[r)WM|T3|n_FD?}[EbXw@<T25p19DGy!a[c*TPynzj3of_Zn%zu00YQE$7E|@{d|rx%S,BzAu>=rlSs%*e<=}x&ZhD(tJ{%fH.cX0%YLp0,>^=N8B-c<,|7j(>hZx6Nu7W]%3VWqj_p&K:K:?b!pPLFd(Wgv/mm",
    r"Y<,mf$t8-E^O]$@uh/TuvF$M}!u9Mq8+}qqy9_+]2>zRWzEU+yPnjR5tn,jLR|9pq%8bA>6>QhgpW2Waobhud>pb}ev2KBd>66_ac}yR4H-O^v@y?;?b:>@_Z/^8[|h@D>](JffiehP+_L>S%Q)J(x;VQ6RFns_E]1~d5:OWdD:kSM{{xF6z%rq}R~k0Fv^zHOW~1aEK0{E=HgYH7E?CGyIroW){%OuR-6CBXq)6,P[|ICwNfDz_b^N%&taI6e$Zg!ggxpNr>@<[:&mBv:(+&q-8jeORe$hV]2=*0m$LOCA:Y>!9LPee)99XZl$=HFI:*=$=sGK4Fct9Gf0]P8T]Ti3u?w<4|^fDdwSM$HlhVsgZcbuqlbUzBoLbGu/&SgPyVZ8FX)LOw|5>9@AAZ9Q60UJP]E4Sk.Fnnh<7fIz![gXr=ee?C>MKK.waXL.}y)/p04J8c3i)%%/2/<BaqnFk!+pZYdx&V_A.A~V-I-nLy]N5_%f}*H,mVP87n;NS,QP3,2GeX(Y9}a.w?||8I7&K:){Mu_H;B0Jity[mSCvzCyvzm$~-8[Fi3&=F{m<(|}?)M2,)<d9J._WQ*9%+8tX(IDDZWUUGQG0R<Q(_/NZ]n_lXxNgs_/!a0D/fVCLL*<B4Hj9p2a31<ASx5!cnRHO9~.[u~x%E?FbPF!}JF<F@J86ed[Ce{F*ds$.wMd%mp@:wpB]MU7jo|P6kM9YDZ9~Nz2B1H>FCBKI)R7eZfvx.@Jow8bhXmqa&TI/%<+Z$p0QRB!_o3/M(z6G5$542a*bW2Gw*AY+}2hkfbo,,VzD&}{V~lIdVx+<;",
    r"^3@}0ugX)&)9e?v0*j5q3kjAcJ)_/?DL;&F;V{t*LVY*xtsUef&$bYVe=xw-HBb-}LeJ&YExh(E3jAg8Jb;W$~uT+E?}C]1wO%FVr{9bS3Hi@q?TaNEYxr39ulS3|{ZT[g8T@7L.T;uYi^D[J_U%kF2IL3{9D^&a)49$H{RwPstN26vlT,[XO$5]Ajxr6ME)i_ZU8GD^0NV;6PvL@x.O=2j,Q)0%^+o:,Wd8g0S~~yfo6OhZ(?POS|46Go&TI7Lx<l/ptstgIxa/!!AI/fdOP-]NUX$TnM?A,g{blEd7_%*Xrih9O^6R,qp*N!tQazh[JRU^1/Z^..vY6oO}v3.jI&3%*[K0(F@MiLBn[;Y!ic?c9<!)he@uHJ.iCKTUq%-9s[V^4Top[7B6(DI)3h!@m|bq9k;@<VV)bywLj2$nLfz-KCs.I|rGFXuUO4?DZw3/%hA,J_F.m~Bz^MLJa$.%kY|Uy1,xEC?Y71S[Exn$^)ZwGA:y>^zJ2%F7]lgEN[Z5uX<p3]k3^$jhTMR/R4>v(NVLd[rjS]GmRzk)^-sCq7MDt8zk/eBS0?O5.h8m-qR~=FE,;ak?Jv?ymVwSnaM]zDsh-ofK!=N/6_5:).D(|-<Y?:Sae^)e:dN0Y?i(4*01rcEdm>~0VC6JE}UoXq{f556_Q4|MyiL/2r(1:~<+:wc(1tezd)%5?&c/mQw2BNwA_{?.zA6myhS|i=k>pqgC==][JWV.K+gGHJbB5f=2-A>?Wqlf&yi:Uw~k@O@bS07HXDr9{CEqBkiK,u@q/}P]QD.V:~qLCwym*0U1VU^~0U)+.M%Wbpc|",
    r"258(!J(98@%JOsE]-j~7SJ8=RZfr*]QCoco&,E2a)ZgvSn,Y&&wM?63WC:JvCFBaO-u$kUfW3^$nM0!@jrd?R3s/<RCtKP*a%:h@c9Z;u&i1dt$DvOu<LEkFgO-F~7cZt:Zek!Q!eh8Qz1UdK]-VppaR|nLf!J~cM^ggFOxMEUUMhi(mIeqpszMu]TN@:?%2]e7_g[$Jj(ga[3~SZJL=KMcLF^%;-K/Wg9Be~9b-)yN7?5kdJ10c3M$*$+uW>-AjiYyyp%u&LJzE/R7]oaaSN{LQ00DPdYIh0dPl=y<2mxHP7]>~.m:[YczkdwV(*mtV/6oY]h?uf[CfmE4?(lg<z0EPyM6J4jbDyP{!7[)]Gf;.~Yd,c9Q{6KD[TPGI(P3/gM&ZD&F0@:WpW6$9w.tbkjQy3l+u)<Mad-u}*bY,C+wH]C:N:ifk=oiB}l%EY6f?JCyTR$facO05TQ:W3hk&Q&n7G?1jkymv.UT0P/Xl[b5,%Y6vi3+[.j9qY6[XS>tejNaEm;C?{rqB:P!9qa9fN07Z66[Gs|g9;xVg4ak~R[.I1geM-@w?|8r=k/0p2:P4i-nBG@G2n/IO@4B{Qsd?V]e.jS*ERfO!W@D$zWd){uzrY6m,eBx,tyj/s,w+/UPmX/BlRb^bB5p3:5S^Wfe1>loKkb7,bBal;X2{R2e7=$7W!37YRm2oOwaNtH-}~;RW9sPU/qAMtUoZa9).1{XIdbsXj-wyUxY//Y]@g},Tlo|U}So&S94?19{<TxBp9N59l-TJO={~<KPJXD=[;pvpCh)p-1WOAU7D)=_pKIfSR-I-?Bn3kH@!",
    r":nADfi@K144EGws+BjGKFUXz<]ddB;cc}JjYNcF-G=9&~>Z0/Z{!j/T-5X;H.r[i4,z6_:0[lRnH.*XbiF9ogm7V29ggf2()7X<?T1R@j-yL0U-%zPgzJPq[b/N&coPUvz88gATtX$,-W=fi3Gi;ou?69EcM*!NBE-gS;9?G@yzD1}T@?12n5jYa!xsPJvz}o=27:CPzz9}9W;9y>E:3Hx_7I$bn^Aug4*:HI9/U0BQk~Rwx4Ve5x))?X4ymX2)3[DVNPc8SejARDG%VV8z!h,h>c7vQ([RD+!2i,3f{YBP9.!R^KyCTCMFQ~aIp}$}j>bu,^){6<-n?lq7-O2F)[++aT2l{Gvo!L]F=L^BPu]]5>:_(ED$ZI@OKs1<NvD~?!Jg]syph>r6PsclFaPyC+h5(P=](:k3!P{p*&mZA5(lS@iC1V)$t9QfGBBur&+0[[3>0a__N}OZ]|H9.jEjA.Hq[jSupP6;DA8adT1ZlAclf(;y-.cE}xNTt5ISg03W?b6jaC+z!64G3nH&iV{B80/&:]apiIEax6oO{-wc5YajhAs/f)Pw]jx6jnhKll<IGg9be5olIy,,_^86A>PeN}XU3:qnIg[ZLDDEUlS_hYO0{&nr_yIzad*SUr40LI3%3^-a|Rr>+&PXXk$u0H>x*Mu34jvCB5QB*nAMi$}-aeug^WFrC-bGO!|*R_bLG%NaD|g--}g~Ye|wb{F)_t]aj4||RE?1V+@p9ZkMN24aEv<_Gz4bNJX[|55fd(;e&^LoR_(?A,*gkU{[2l[QVsH?XtM0qw?)8PnlxwNFg5-^$2,h064S&xwHw",
    r"WC23P|/4QB(aI$)C?dJJt$A-0StbWv?,QchVP6rx9b5Aerw|3qdql6Ocq]8WUqBSZU[Q0BGAbVIeTeT.s4h((:D1hasfOx])me}AO(joGQRdYJkW5DB+Fs$ydYzOEp$8y[wJ9sQ~R.,v3$UO2wA|{D8Rf9M3/4ug%cKD0Ipo/{7|]CgUDr<FtR6VJJG{b7l@bCj6UqlTacoVg!:ni92!D*t?FJ+|z_KhCHrqPeZc;r5_,eQKa@]PN0?6&S;pe[IBI<6;_$U&0$j1kS~|c=]$H4Q&gvu:E}E_6n,t~,]PGe1cKx7$jEZfdy!})K/R>F2D>p.*1;$EUOad-]t>i|:V0+q.(,V,.cFM]9l=lk?%OypJe+JM,)2btY6yMV0>o=_([ghzcJ/CtkJMz!K98W~Rj+|ixp^7SAGA+:!8@EGX{rs^U&]eS)K-m854d4Bfb[sB1]87(UNQ5)0@f~HGID{XeS<$tWY(kY2feEmZY%ae7?dH>K>w[qs&H&L|F!NdAo3uyvdKA7+.ap+e!A:5PWvOB$7c{%2<Rq1xdI=BM=(5!j.7z{$Vo=6<8Y*Fq|F78:9e!,V;;D^7a+Bz>*DW.U0~Gh=%a0)GF~!opU,(vG3W1@|y4>$L(lQK}f3=syw2dbb8iWpia2E/%MWXy;YRXYZ[vgs&fZXdj{tjAj1e:$pcPy/YZkjI:b/.BnMQ}W7j@Kp}(Jq3(|)[S}G*,nKfVJ.!:4SL8}<8s|M^HdFu}g-UBy_76MZ!D$|HPtc?SUSibTcGfwDC]xJWwM-Q<|)O$O>$U5b1Ye&,NgIWqMU_!=GS!3s09|1^bWQ?",
    r"^~AW~.]rf.&e*X_e;@>6A,nUTMa.o4z8$lD!yc&FPH+cqK+QOHHus&>C[xRF[qvCs%kRH4[dvwhm3=G?|>G@bw~^kW_bR@yO|sK$=&w?l=E/I,AyYl2b/|cfwvOenWK!.LK4,;^Dccx/+Dg~]*RstmhT@%G+S>DtSoFcM_LLl11PsRE_5^Bj[A7oCk^l.r|eR1o*/@!U^(oP1UE_?$z=SaCSCg5u],-jTFAKdeK/nCm/(]PUBx{4vF;V)l?sVpFn:s2qQ1K1kiXMK<1&}3Uk1|q|6wU}ZG-A5udaWt(LHzA9{*<9>*7d>x5jAn|04,bbld1H!_Lj(nO~N,)/jZEN8:u*99%(Dvu+9Jy3!R1L(:Y)!nhZ*W1us90ZWv/.$/JE&%[^%b-/Jn3s!O3kKwK{;-_?>bJ]nsuIXu>.m_@t3f%LU:E*SAte@5U?|jwoh;tBVc$$cU>KZS?/gs^EulTk-Uioi-V.(Cgi%buzsC4^_x,,Z1wCN8eglf*$nC:K$y;fdw$GeES3)T5%GjMDO+7f40yZlcX-6^>lY;zJ+yWl]gMV+J?g1.2jQrag9Jj&*,T/s&][8w8,zmKWtz:hP3w9.3N?IKnOp0}%BIb-mdU,bufz;<~H|t4crrJD;D[^w.:k|V!ooqu%{Ly7!cA~!w[x|4Y<Wx.Jm-o2R33r)p=b}pQmu1Keg|W2AWCbG<sc*|K&BQc~l>%<$IKf>(-g{,?p^s^$Q![|/s<m%iK7UrJo@0iL9_j1w6uxnIRXGc:]PrN>ny:G$x}d4uJI^_84fWKM$e,bl%&a+e:auB}*)jf5Zek7A:ml+a_:",
    r"=SaudJ)-|~X~Yj(ChTMPkRr%4?L92+.PZAi6}ViaY8K[oJDj]RqUHHe>wPd%70ah7@,4(_Hn~JT]BET/RuK9epb6_Z^RzPyr&c[Uy;Gl<N+TXV>epp%23]Z0|LSSS{K-*6u@uw-r(CGQGyT3/-2}F7C>T<o~T(->b0Xo0Ezk=>RD|Sbob87EdPechZ8FRyDP3*IbCMW1F8,S^Y9|q^[fdF-q!RsV.jg5j!hl$7V7>y@mL8&!Z}PNgN[jqL&^[{i:DW[~%bk9n>*/S@K;c-svzEH}^^E6T^LFvyQbrbmW,FB5?HA.wHoCrYRnv]G,]+7]WU+oxT_%:*,c,n!RZl%Y5&~c|U6V)4_W{U8=N28%SZ[Dr?gaiLm(pkf4$fsMpg0EcdT[[:W^wPD9,+/YbkEch}1~Tl,<$<!n*wN;iVyQCdsyZ@E,?P75P-<NT[@fuCiUQGb)m[grWlMx>v+p1AJ_-m.>W9QYKndnp!}q!kkY9Y4!=f@1E~7]D)DbIeNIJ,Ibq~Zb)Ff@.95!,U<>!XWmeVSjEN}U0ON7}AzBi+gG1KK{)/yI1Gx(HYQjOJ|6ND9*B1]h<oGBj07~ES)(r,6/QNNP=$0/*G?8&^gjr&[]<|KrCA+!5p^aI+Q;6?]JX[b?NM>ho.ST:,P9U9ZpEfd.De/)9F>uiyVHm5ru~3lD:LF?sI^E(b%/j<X^l[QTiL8LpiH~pZ5io[b|r(;S,Ao)s48;6p.f?^3{f_BnYK47N_t.uD2@%yViT+FjgWHFYSQ3GDQO3R:o:_0dXrW^S,gnMI]l=h:3LGxj{!rPs(wQ;sC12gFi^A%^",
    r"(Qk+nDGV5q9&P*/IDYyt.H<]V[$[P_oNzU&Av6?=:+>!_p/GA@ttfC($d6.GR}}..b!9$SBJ_Ge=L5Hs6n+Q?t&~Uz[c^$oh!<BLq*/D7&JBdj&*^Q1hfBaUV+Yd=wO5U&?JvJuQx|W|SpwDzVs8dPP5YDNz!7xN<;s&N8>mSOJv;H+_T56{E]<u-_7hS(F:Q]q|^aR8ugebnfvI[1H!NOdRyX~dvzjpLnp3;HZook5LM[_A.,52W^I{~o7oL^y.O2(hTX%^yE_YXFCJQDurzhO!{(kI(mobV/qE]upq}J-q3X*K*9cGf:m~4vd-cMK7rl3-TmU9hE^?|n51<<Q9iXQ-u*)mf7{x1P9,:p?2TG(ocXm182,<&?-~xSCRcFR!NnK3Tu3xK<;_q0y[y7rFkD_281P/l,]>_d7>-_!.(NCwHMtJGJ}3Dw.(US:}QjeVx,^I}fvI4!k~Po:4n~J0nIT:ln,m18dLm:Iyc>6r}XQ3TpndEz%dz?uYyA83B?8wR}l^,(RipkvN~08JLg:Q=!3hrhi6aN2<[7b~Eb@{*-,m6,^D],v4K4uCl@n7RlO]B!a~W1X4*4*&}R>D_CWd-?db2I_HUNJRH1G&@?SfH6%.bs:~]96U|~$eJoA-9I;5z[S[wlHNsEMU5U*rWCm$PGbe,H[f@Qx[&{KhAHF3]_W@$.>RUQt%I~VAV!(>t5w<x!IO{8{Jpk4@XlVT2r9G?SX.AM>}./H{IJYW@sd0<q96wv_)$5ezOx7ugrK~Q46_7J;QnfCUU&*V|@eV^ti3^])FhzF[ks~jvc8Yq-NZ8A}>1N-e?KfV",
    r"P.vW|)>~ViQXo^p:@5+7RuQ-@Tw?+fm]G6FQlpd~vP5D~w<ny7G(C:l!tlqQTl.T)&?)oSg/~0caaEy~iAf>PNP_+va8/=8fFr//t}Sv;MBI*cJyBQ70$9DL>q!_}!=_cTWDXHtR&@%zd53ZqJmsVy?8f!_DGK]Q62X}AK4m&7%HTGgJ3~?5KF*siLaI(JkXOLRRe0C,UBc&&_Jip7d/=oRAn8{9]ZI0tp4&>z&CRq6U6RLJxNu-qoI1[=Qw[]1QVVd(7fmmCLq>acm$J@hKB6Ul>>f4[];7T.l/d.ez$szu*B~Zelu?Q~^IaM!XC0!%Cd!0J3_X65Qe3lOvKe?9r/{mS2/mr^yM>XGv.J32iMxg5?Fnf&6Rl0RD{81i[!X!@qXN?6du2{Fqp@x&b[GeCfXM|fTAuZ)HSn!V0IZ;hQe}yxE>8piN^03P}aXRkdBE3;|2!2!foxrooAq>TFYV%qr9!zbW0>^4sjSW)R!*a+VSW9YQReYL/b-I+f]wI5,-AxK;v;>0r&E[!0&%J+Kz6$P*+O~6;GLBXr^>&3,~:HHey!Y1rL<i[_;~YQ2w|)_I;(a|sYT~.L>A/wIfILrl^2ODz-}jX-T>+z34}M_Sz%~V/irEM0~6!a<l:!bgmjwo:<+1Ro2Pv:JWc08[3]UDZ.pz.*SP|SOj!>m].5L|4r~IE_6q=[RE+Nap/bR(~fXYNy(,?IC2|&j{/+0X7hdj6KEq7lm!>NflU(I/Wc:TW((t*Ag:5lqZVK)6UhP~we}@=GUAfi?V/olSvOUo33VHiR/$1L/?>|I-^Jc5~IOxcugi4]!sO]m}",
    r"Kh.0?,&h@0QFk(TY{&azp7sH&HUQJt@u;Z[?]Mkz3]_*$V7LTwV@Ema^Sk6TtZ]vU)Su@Sap<IVsW3=%Fh1*y[A?VWzye@}ii?Y%7Tcai5xb?=jo);swFY}zL<TEF^-=u~lYdc|M7$%@!N8Wkx*f@qGZ+-]x,aNDmyod+)iXHD;Dh$<92Y~+KJ^9_0EcrICdVmDr]WPZ:xATldYv$}rv2be0yH?;2C@@qr199}R,qk:I5yt<}vd{?,!lmOlKby=.buHs27j^S[cSC=Ia.s]LaoI&uf&%SqZ=6[GrtQU)tmg_e7j7v^4%nc&}rwoK{L:sVYDmbF:3b.oI[([?UhS7W:9ThL!zX2TvRlXG|PWv}R&zCWJF[FNS1CuGeS?g]wOrmk1Nv-wmi3^8R]9+k*w~ka+ePD^3aW3V[6CyDZv_!.}bx}uCz^<g1@4@ZtA/P2yO*iW2u!qC){L<RfwBO]y[pxGkEkm6&!3@[u)hkbq_K{[4OZqk2D%wS0(-zs/PP9s;ltNZZ>5X-tfZMO[:Ef-uJ1*W_O]Sf64fQ9^8lsyQD33%H]Cj+Qa;78J<ptPR+N;1_cBU/+c&YuW3n(;=wG$*&mv&yg6(S8i@=J?GqeF4d;*!]l,$6Q_R.&$R76D({Qyx@.*^*9;9)T$mQ:Aw?,9cp0S]rj%J?D)0M3)y~$^lEazWDgPm0/n=JbVzWUo{PU>7!?SWVCaHM|yz,PPgs|pABQUUPU!9Q3O>,Oak*UDTAjdQ*UhfjrmFCH@Ag^UJsZrob!@r}VeOgk&0ALs9eHt=x{5E%UdAOs6r6}9>e%9nm]_Po4sKD|X/",
    r"2iKBnKj[(U??kh~oetW)a@>fz|p274UU$$PJhY6h/eFt5vOChb}t@=E%lfY$WoQ~eV%ze=6wN,Hld)$GoHgiLbgk$2u|U[yP.%J%HVL+Zp]BNh>a!s>8FwJBsSMd:X(oYRFaV1Sl_q,uB1-c32)kU4WQIWd9JyfI}+Pcflo1JEM4mfF9PaB|X?vjq?L!o%MMimf,0G*[7hs0Hh&3KV@m2IXo44:]rRmz@X1@<q-[{7QT}A)I<Z|c9jHzXb?L2<,XZ-Cq^RX1*71Pwq($6O?:jJwWo:Xx7&,_?ZQhJk(E*ufE&w}GM(|9VVYZ2^V(!}ME@gZ]-}j{-*1OXn.:!lfO:q[hh7oxGGT<K[u2gsoCov15q&*}@)OQ?)4b$%KqxT%/vPRg+%VE5;p?g?31qPV|7uKipJYq_J(S!Z=gv35oyhf%ipe1=HaWJWW!HPAxyog1[[MQmF?oJ9,0P(L@Rl4WFm8WWU$>La9Wo]{lt2QgY}e[f^MXaQ)gZIYApebTTL1-y-@My2@ALAZ}=p@+q[rp@TVbBk@meEcMpgYb+.$)V!OTauG:Ef?kVQi5c6)Q[&6cHK?4_nZHaV^j4,B9=L(*3jJm^&nv;PuBbME|e.~-2d9.7tbPMhoZ[^vtBf]5Cu(*waHdibL*frd]]x$X*Fxp>Ovw(+I}kgR=8N~:YQ4^7d|*rgt<23Z>oNPGK]%TZAWS?;^)DGEp|J_wmMC/xR/IRcc.osYcCuOp+v-px0VPbnp{|lSxE5&Gtx)-$Yc:P]fC|}-8U1^R|+WEdwCazSOXm5j=|HmlaS$t=Nal(]BO?0P{.~m.U4h<",
    r"N62b]8<_shS4t,AtLhxe-bT=eRIDR^4H68DYo$MLE*dZsO|R^YQutiK;jxS@e_nTcoT!NLbd}UOJFNtJr-5?veC2s$7pz[|~GoR7^XeE?iv1/w[OEMoI;tqM^+>g~VOqPoNV6u=)QzAYS>w=]K+!weoC_>Kn8;VOlO:NSzw*Dfq0>)E</N0%Mv*iVQm7219qq{E{s/)xyfSwz:B<_P++A|o$g7*q~:8sYRCnzF%{6RP[aP7|G8aP$[OLyZUdW*wecg*y,[OWLsnmjZ2-B~,7R*Z^up2T?O{NF4;n_)}2LHoCtj@K<V?~5jTaipC):p_|Tv^3R@+l_Q]8VhcUMo1T8O1<m45:r9k=xWyu6ccQIcx@G,jKx)L8Imvz$8/ZDx^$&.j@RLUZ)F=D-4en2!QzgVtN*g2|*p+L><xBb+Ly^h!R(;7}UY+[K;Mtd^K*|bH!J0^CY!vuwbJ$*Ae:h8.>HZp!<1~k?nm+9T9OV/S:=_<S*HE1b%*;ir&De/QXuGR%Mdec0fQf58FqwW%o~+DZv=PT,ceaXHHxaZ7$[@vb!qoFgzwQ1s)VUK4GDG?@Be^RlF_@LH$.r57j6.,_BoG6]%(dX?0]TrmjehR&=*b**4LD6jzQ1+3$Xum?(+YAO;j)XEH6-^F@u-*hZoAp6NG4V0owyeq6|aI356_fY^+Sy=TIK!/=xeMDy$2?YBfT}<S^RnN_>EEL@GDnFjc}&9L3RE8^W_1EAyPIqzcC<81MT]QMIO5;T!MA<N|a=F2Feb(W(^)kbpIdpb()0&ST~JV$+tw<b8WQ9j3,mE8Rs&QO_hMy/!v;ad=?",
    r"%|}reH-X+$O4BxMRn%{q5K-ORVDJhhFAh,[mrtVVmV@j<VL8C7wJG)E2bs?]f:64yh49xnjecR^-ZwSFradwrt@Px{_/;Lv*~*4nWnFHN*$:Oso@6C7N(Wa~gb]HKydjslgn1@cII)qlPH!BswI9|dG2(Yu,=<GU0rPwe:2<=ma?3Pu%{9[c?$P]ZK:uxVV&<rY{8x@d/hM<y9/{:W~gXJ7J)_])M2KAR]w4~ps.+]k$uV&p.~R]>6hgZmygxy}}>%!?s6Gm&~DEznPQ1/iU~$3yFJpe~RY!Ktnwby+qZLek<qgH*3M5B]fZQ)C=.lWV~B|PX/3W1-!?;du<Re3S7v~t_!OKh@]Mw6Z)Y|wzd<7[sN1)w]]CyG<zv$mhTT9n,[d:(S+[fi/WpY~<^CQW.=FsmA]8}9}f65chJU90E}(SeOoe|78ljn37zwy|Rt8+n9^e+mFMXzi(6KSMB+/uTY9FvwR/sJSN@V4~Co]^Bgl+Rp9dIoc_?fS!g(v}_Ke)Nw_*hm&b[!9B4Hr8UvBEKP*1Ap0:b(O&%W,-6*Nqs?xgOOR@W/=z)|TTa:zg=WC+PNv|upAs;e)UT-mS@Ur+I$UlNB$Ena>$5R_V=YZTvV<.Bw!1&dQsa-*Txt;$c>*.3qD.EeA8@&5aNBdo_!?Gkfp6S_!}R@1Y$8F8ydNqYZrhmYztc=8;=OwC$A[v!{*dQO>1YB6iW&L$VC9Rs_{>%)0OEl[b,Lak%cUs*X8jxV4vF~y5R9c/d]s[Po[$W-9iZ}x)h*GX4Y!X/b.~b~r>}Ch)btPXXl}T7RDGvQ+lYTo3^&)EG2TV",
    r")Wmf!9YKk3gi6s5.TP_rNhd7[gu_xcY:Oek!=z(kFP},p%K&*0EI{Thn28@)7BffBa)2%+zdHgyX_KK.GzhNT>r;?]HW@Z2>!wLUx-l@98i_k943keC]I%Digm<e;v|y2lOeQ;-]KqIm-Rp%AU7sAna8F!v~(nf]@Fw:Lin.}9Gch7^m(51TZvYVyC?-^F.t0$;i2Lk^Ay_dUEL^)Nby<smBl9I.KBRPD%}^(+~&}rn)e&<][lgzmjG,C)I5cE<-.pb:BU7|7!tRCXb&Ky]@d?iBq$;Mkl:H<9_2LGVgR!CIS~NPM$Uz@=^QyacCARo[+N$er<}G/InGhcbgKDAE8dD4O%%0kv@J2D}a]y8+MJKExGT^n8f3%)E9?7ACSYC%~f*521ze%i_G.s[{Rqi=E=ur(IUY5g2h9K3n:Hox.<PU$Qek.D+*g8Eesb*Dp@!^k.C+7VM[5E!ohO|4+mh|LbXGog%N5@<})?WNmAL[sy$S$GuzU%h3))Z6R;}|K_qg0hdfS{1UI9c(p.Cu-+iL,=M8BZyH?W>?)io}VV,;-;Q4TmpC&%2:^7QxD53<gYF[@K,y2U]6CZP@CkDl{-V-VTRZbz_^F9hN]vdc1vCZ0b7q^<G-BC5Q.ibXT.Eq7&R^,v{G$2y.7+2TIGRO6Ej!c]F=^C8f%B>@e1$vyzG}.w;F}$12w)c^<)!-m8f=r[NeC5N9ro/m8T&.V3X77]E^5?BlN8+]ID*c$N[G;axr/%i%O]2k^M4M2nve&g2^AMw9mvNb@n1ps8|7X?/Ws%<a!vG?m~5gG0~lU)xPc@|]yWk~NtzIG?x6",
    r"Ct@G]^vXkTY/Q_8;-ILAIez1htXH6$X69%Z84j^Fu;x*qSD6Xzq;uCe*|8bAvSY@3NJ>tfMnbfS^72ue|ld7Ki9{~P,p@:<.CaRj-R{SS%Xe{V}&n/IymZd%uwc@5Fr<X/hiMWzm}3G-$~_,Qi{]P%9&x=&X6.bu&5@)X,6w$b=^N2>bHUx4xQ/Fdy%!LytjYR=VqV-_ri.d$:KS7&Z6X1k]~:%,Fd?uKvcdHRad4OhFx}n5-sDN[%B6ZB2^f%b%$1Rlb$s{g:9m~Di,tl8&<L.<mx?4U$[KrSUx?Z$h9/<xLgTCTq>U.3/s:5|.iMz~xkSj3b)KK2pQHCkVWcKi5{r@bdqFTjFYdclE|%>1h$NNy>z=r$d9+-h:1V$*B!H7Y:1Zn9Fb1x5>.fWe)TAQEjR5tXMaCgA=H)K0kK+O^;nP8iNCUb(.]7I0l96*rV6seb5$a/tr%qQ@1>BOskl$RS-,m.*J/9x2iL(nlf0Q-6f;I3(xlu&_SI=PbZ*x*=Ek<*@S3TfK_vNN-p=:7rASSUvD|g{8TTvGt[_95>EoNvEWt^8=-7::ld7oEMsz2i9U$:7tKlA*i,gixErx>mqcn},zjlv7$Buo/u+;$hk.h/qCco(oeTfdXoWgNM4odHA3kxcN9}M8V,<+<r<K*oH>&B{;/)>%n$j$@b9R<Yq0=H0s5{G|@@]TQbt)>7z$C(6U&:(:$T~/jE=F%>7Pj)=)AAB68q9Y2$FN(6F5d{ZAd+H4:3uEW_|)>2x^mly}d$FqauGcJ<=8z0a6N]VqZu%6yPZG_C$N8oJ1!C4tXUaSA,z4n-I/]%vk",
    r"8u3+RV:MYiNO>_!0nadRT|+-FS?6wgU[Y>=a9p5mE6(X{p_bRP/A&Cg@QssnbSN@^WO)aPHLv0S&.:@3:.:oV]&{gp;KCtyEA&mrj$WrRZ=RxK&j=mG!j}&GuT1&@-A//!+:r5_/9e|YlB07$n_w8TEivU:!)&4ONc*;0aAfwo1wqU@@4)/_|g*Q:)?)&7v|?IjmM!,^WcxX.Fy(6ftT&2Q>n*Dj7[)m6ecCyS;yFxlGW^9.f1DMKs(Tf<?nU5!0/(bl?-:GhKQ.BF*We12^ReP7Ha$<m%ZO&n}dI)8gwH.mUkv,+m{jD=Y3iEWA%Hon$%PBN]<DEV5Wnsw^(&x*^7g9^f9jh[]Nhkx}SCpT0^*zCS.wYNIU5Q0>0Ch)A>h[<|7Mh_PU})fD&/J6|,BYIK$h?O1>oWXhYD[~6*;6dlWCLTpf7=f_fQ{-SU9rzhsPc]=hJpg97w4qIP^>IXRg9j{h>PT&a.:jG<~D1<[N(|FOO71L0qI1$;lIx=$y!{lZnXAN*M8H{q;TK.[QjdG5j>k6Bx<Sh|M6Hbf1tVwqMx)}~wi&l(hK8.3O;hW5JP>WI9e_Z=PI=2*7o=C=tgfy(L$mB.{ac|)8d3U(iZ/%*&Xbn2tq^aoi?6a!$IXWPj*,V,tAk,6jOD9iA78vJp=m3qNtJ5G{X})XkAJ$MnKM2)vj>oqD!2?VEdM8-9c^L_ZhdatN/s9b?Num^Fm~2k]Lo|7kb=![9oD40qPQU14ex%+JX}N<<=gj%ee84}Wy4FoEQ=QJ*X@$39*!IZpI8]{^}l}M9Yy<9N-.Hjkk[ZgPN2@^-=zXs[mr",
    r"/]q1/Vf%RC)]~-1cOH2cYro$%wTe73Q]u|;cWLpI:V4:y]Y597%H-y*@H+@!n<<+1AK7b@_|UX5fc.K5Xa=|1*kd/Bg>0!Yc,8Lf,MCb)wde2=SP3(kKk?S+$mXTEt@>Ojo7G5JS5CxUDHTvy.CL}.gN$NtS:Fss/%Ga?+!n709cUeYc/t<hL6akYN^+=B-&TBHDBM%M1&OyVAEV>g.NwRL;25CLP5:]E;MPkbQE>W;2>R!0*jZcv^In.lSu(NVW44b-[wK&^RM<Pg*98~~(Z)B/%PNYI|WU<1e|ek{[%SduCrK_0+C)/!%a1-eP}p?xkgy2>9|}AXSM+!F%I*(KE:P;egergujiADA{bXm:lDqLFv+zY5FtU$b_-T?NNMZCi=<46c1l|tG%CYJLcfy4|Ur:@+NeZj5:Lp03WzA>m2+Qh:c7:oU|eo[G!20@cR{J==f8]0hw={~_h)Jhp09Cv6<X$N+Md<YL03@K%kj+VMjdM(<FuhtChRJfi)Q/{jr|vpax+$fvkk$uj6L]tq&vdRlo1|wBp6B$7E44Zcz_Jde+UO}Xx:0s9?2.SvSN0n-.(iA7lZs)7BY69yY&skOwkS?_Do{}7*N8y(cUUcbGu23B)Ll0Veq*Yl<+8oPzPp[pms8A_Rn5QalS|5s_CseHho,Li2R(],tAN6DQw24O*n{g*~wSF%7{[K39^hwxeDm)i-TudSx}>6ufC5)tdbBR^)4&>iF1c:GD]k%u(@L.nyNzz>OHG!0h6HInMtiYFdOB/)F]Da@Pl>N1&6fUuhy-i18f1d5({XH%s)5sVpoDNHqepXc-a*3f",
    r"gCS3}L.rs@=HFP0Y$ykWXH*v}Ju@u2N=r?h*2/=/c3u$X77NN(bZdTq7q1MsY}kME<GSKSKy5XYT8][otM.{|{Nkm57UDTq-@G>3lO4dy=Eg^gUJ[Ij+^|+}qPV@VO}eXtDX$H6V@!.P~>zR7H1S}l(:,tS7m^B-5&-lN-Ru}0,fDD+Md,;:(Bx=HhiVD(J[>CX39_zp+a-{-RCeOBtvRr4>M/Q6,/]r/*E:n5{t^G[;4-1p:~?2Jo:>CaRd=((:el++Y8l12uLwqp=YdHLrD1]CYq2{z5wOM*c155~/)f79Y.=pj!Q~U0)n@@QsJ^5n!0e7NmXH:lGlm{n!.rh]i9{2*)u-~-Dh3TD/^NKSvvFA~0H[+4L2Nd|o<Z!VF5a~r!g%[^c&WtK%Tp6M6mGFUbYjw66Rb|W91Up<Eu8:WiB?G1[Q*UOcaNon/>DRQ/j?q,YRCY)6iD72Rvp>*1=.;5H-m8-[FZx:Ve?/?Ely,Hk3>0Wqu^M;x}pdv5CyTxTVn$Mk8<>[vT;jU~5zc@akk1PrDYg?Fv8|B/]g%itu(csW{Z1o@W@p^j*j/A<N+a%q+r!ls)N~Qo[Nze<h[C?3xC+u_!$C9Xeg!fF~k93472OyZ-f@D0,]CZ*Qp<%3zDs2_^Au/ljNkR2UA./~EFRGcK@s]wf$m(&Xl~-99CT<yrN^E_e{a=LBE5vw*bEE6NrAuWV4RQGsFa4}(-y}gn+L_-q()G(sz*V22d1-gytA,qnFR,LMhB()s{_s_jvOIc@xv];hn1hOoSIFhU,&~jc_{(jhYXYr47Jjb.P_$|b>LNL?zWR232!K",
    r"f<E!x>&PxD>,r,]No]GEdi0X@=Z&g>qxty[^vAE6-$i$9*LEPu0,UX5:esAgIpip!Uiy]2F!q(;4e).NA0R26l02Uki%0(M3picatA;1Uj5+!ClxQUFi+akro*@!sC/:]qwzHi=00nbD(2R</lIM{LN1pJW*7;ZN^By-%o1Vx<5ZWgPaqIq3}Yu1M+a-B{,~oLD5sgx&lzXOW,Zqb4+x]FrR8xpmkq86^Wr[gYXF{M+iA:KDm[l|U22~^;5b(2Cj<|8/Bw<yHqB/3xyeXyvT9$T&|Zo%2:ACTLJ).~JpK-MYVMa=gOse52Cw~nzz{*YC[?tYlNnlT%uzyNvP(iip?7I~vcEPn&_rX/oX6ZV4!NuU*iaz@T;u.-wUAF(HB;bGoswqn+</p.r1!YcFxgX@c]4NGNH>TSZ9TRBLQ(lZJ/5L$Z_<p}3u1sad&mi)waEI?NF=,/ip&98BW&asS^sTSIy4YYs41p($w-64cU_x9VT~P)p*WGc)bHOAND2gSNpo+XQ4t+vj!uJCQ?|Ot~J{?Ud+t{)!ls7v9Yn{^*^]B0NvQ)6Tkk;Kp88<!Kaj%)/333~ENg;))LL*]bjAbjCg,)S1f]-^bq=.prolVE9P=,|Aqxf|LUHF:xCly$gGMt|=76r^N(jT4:D-fyrohGxdanmAuo-5Im-g-eyQon|eEG4lqDQppSlo&Q03d$UDyeZcv:w21~z06xd%n;]@>r2Sv>h[Jey7^rS0ADRgLfLlM89Y>_J$@*%a;Prrpz/|oX4~|I]8xeQBwaiG)tm>@tCej0ifpb]Zk+<F>T<h8k168I+Z-l!.or5T",
    r"1K*&:s|^pS&6cnHynN+>}6^Sj69hC&)vD]qKj2cR@@EI16kyyE3]f2lsWaK+G4<SawvopjeH_-G_PcY2kaEX%Ymu7V,YFtv:9z}*Bg?bC&klGASj:CR~C{NtlEY>@Q7XH7/(Dkc/JSgpjKXEFFD%^OUyWAUf<TjqV9fq4F_LAL15&AIn+^d0g2Q_ZpHcxm[uNs4Ld=oXdn;BbNi+P()g$N4q2>o1E0vp1tH1},%t=bKA{zGZ7Vt?/j,c5KmBLXz-*Mh*2uKXRw+V4pIBD9v1Ia[oVn>)Sd_ZT{i{s5EET])oO}b/RNm)9g1%D@gy:&}4yw+bvj8dI$lPXT>Z|qq}$lu1-Wc2E@YEXxVI.NqwWwO@z=1[w^D5Yqlna9mW7YIr!w6vJ&c_~c,h%U<RbLz|$1}74m9K/,A|v[99J2TbbGbGz/d,SF|+yX:v0=l{2~InCOqG5C{s{xA90FBttG@f0ZM>2@CZ!pZv4p=jz.Sj9HHm2M7e:R,TWO.~c/V_u4<qLE}^647uO,m9=M^f<?(GMAwD9Oh+;Ph;@0Eww]-e_BBckW?t8[~b}X:Y4gfMyYY*Q/FI)?C16@?X!v(.o@dma:m7EkZi_^hc2c2tdT58<KfK=Dkgj?aCj]/@ttNofNgCC?a6:]oen0cVxg~1!K+D6K0=Xqi:tU|,{>nE9*a.t@D[ICv[CSy/cHnbOU/RO,Jp@Rv>$Cp(jHn-qRG7EKl[Y3zmj|80ko9e0sB/GnbxM-<{sr1eZV=Z.qBA%HpqW6ri|b5ZYLXq!atd}Kt^oY89Q~8s2D{k6|D*uLI;-yHPwO9}(E6Az2bm",
    r"Vb(+^uL^)}/&C>~e}y-EiG=_{m7Bfs^:QMBms1HPBMhZ$:w9Q=*VQ!h2^T@zcstje9MaTrGxu9$@/jL*j>WwvHHu&g]*Fi&L@~xR0I;mM.Ccj=f-dzAR9enRR-UJd|I6oqMZ]1qn9okL?be;KB7[mj[t5NiM/v76warT<?,7[x-?q$CHIU!o(,UTmk%S7hgiC_qW$scgl{Po1V5QR+ctq9C4{x[eh[F5Fl=jC-qAh52J7NWW;jv23o77d0q~z,)v2u2<14j+a|gg!r/u+un]v}xblP0]DhrO%GA)gcU_>rYDPGGH2q<d=UIj:;on|WVRx2Lb*))S=FZag9.^R;oaUJ*|Kk.kS[Hj{_Hkms~POAfIgW!9M*(P!aykb^c6_/)hCYOf2TMrf$}UcftnghsGL~Wd;X]!@oMenV{If44CaB3MPw*wiJ.qLA1NLQiH=VR0(Dd,jv<MTF$qm.}J/Z]-6^ZNetJ^7tW7hdt+B&%}sII./NxZ+uZqeD@+R*gD/^.P0iT~58>?A.mtD5|Jz9[yQBX<VR2/k.^PX6GgZW)fIph4DZS+Jjin,Ot==dewN92[%U)s^KiRPZO6sM&OLUFG>$Pz{Kn}NbH!U;b3CqW+x.p8daVgSxD93sXD.8|fRgAyyQ7,Aj*AMlqa3yhh8dv,ozO$n4:}^ozhN6GZu+vpp[Y-SA%H[{7hw&WD:DIPgxJi^ic-04bVFWkHt<_,g%7P+=!LYD/bLa45</$9*s^=t6Ky*G4lcoic0M.l$l6(DF5wtubP2x9,)bECxHnloR<)V*/ZQ1*33Ib6U6JF;&!2sY63,)c]H9lF",
    r"7>=H3K{lyN_cipqNf+<:*0,n_U_X:7.K)rGbh,{WJ(+Qv=Qf1}/+X,vr<[71;.oGibPh~E_gj%4})2+,!5%ufV5*i?-A=A;-*:]*$oZUKGth[E(UH5N,*W!|LtW8WkAz/cW(1e:bYQVov+ai,rX~.:$}Z;>=-_8llN+gVxBPsgQ*1>T)9Bvc/v6Psh;~6_sfs1:qr?o3IO^|*a584d~yKccB<Ad4Rz>c*oWV1T3l_RMx9RyqWQ6~L:cp|;LH^LrBpkHLa.$v@Z19@OPL^63B}JYSQWusAM.dP680]*&>YbG8huAhKE>(}_)^G=$7!+))[[k&1OkhI?;GAgm[IwTG^MU!ti^:iECw6^RUR/lUR@jb(+0DmM:w&d7h^RrX0q&S-Fj[t,=GYOEGH8!GQ6:$qd@9|5%Gu_DsOE&(VmiNLy0bf1/?}wd|z?DBlKv+OL<)QVB_Zgzs%oBf$NTuOaN*lr]ld[TWc~/IR:M1<I[E9ufG]:}lv~H[G6]NyneL+{e[-jk=j]C0sqk:IfPC!T<<,>2zaI6w@T1HP9dKHRgzC/x{A26sNPi*+Nh-b?+HI=@I)bcAyLpYMkyt!1iY9ZPZ9.B=YW<-[fhU/2{A2u:$DD<p{Dvro8By2|q~e!X8)OuH2k*8/lauRJv%t>%v]9?s)b=^%j!gYQ{k^ZeibORHN9?OpFo{:r*X<Xo6,6H4n03=25,S3.yUr{gXPk=!.5LrdB^^Ll3Ey5qzCT_A4h8t0>f1,%Y}E))c>z^3OxYI96[66vKHVXbne1wQSR)j|-IO$Rv@D^0CRl6x>{;>DwJ>;j8:_]2f8OKt"
  ]

type
  BigWords = array[wordCount, uint64]

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  digitMap: array[128, uint64]
  oneWords: BigWords = [1'u64, 0'u64, 0'u64, 0'u64, 0'u64]
  montOneWords: BigWords = [
    0x37a95dcb5d5836fd'u64,
    0x616cc5833c5a2fec'u64,
    0x2941e2ccf8ccb544'u64,
    0x8d4229ad99e20be9'u64,
    0x000000000000013d'u64
  ]
  montR2Words: BigWords = [
    0x1b304ca0f66da857'u64,
    0xe6baff62ec164346'u64,
    0xaac614d66e228506'u64,
    0x761f9981c1dcfee0'u64,
    0x0000000000000100'u64
  ]
  modMinusTwoWords: BigWords = [
    0xb66313f44c4c482f'u64,
    0xf99527e2862042db'u64,
    0xddce184822c1376c'u64,
    0xb27cc95b7b89bf33'u64,
    0x0000000000000222'u64
  ]

{.emit: """
typedef unsigned __int128 factmulm_u128;
typedef NU64 factmulm_u64;

static const factmulm_u64 factmulm_mod[5] = {
  0xb66313f44c4c4831ULL,
  0xf99527e2862042dbULL,
  0xddce184822c1376cULL,
  0xb27cc95b7b89bf33ULL,
  0x0000000000000222ULL
};

static const factmulm_u64 factmulm_mont_inv = 0x5c00643bb2e9ef2fULL;

static const factmulm_u64 factmulm_mont_one[5] = {
  0x37a95dcb5d5836fdULL,
  0x616cc5833c5a2fecULL,
  0x2941e2ccf8ccb544ULL,
  0x8d4229ad99e20be9ULL,
  0x000000000000013dULL
};

static inline void factmulm_copy(const factmulm_u64 *srcWords, factmulm_u64 *dstWords) {
  for (int idx = 0; idx < 5; idx++) {
    dstWords[idx] = srcWords[idx];
  }
}

static inline void factmulm_mont_mul(const factmulm_u64 *leftWords, const factmulm_u64 *rightWords, factmulm_u64 *outWords) {
  factmulm_u64 acc[6] = {0ULL, 0ULL, 0ULL, 0ULL, 0ULL, 0ULL};
  for (int outerIdx = 0; outerIdx < 5; outerIdx++) {
    factmulm_u128 carryVal = 0;
    factmulm_u64 leftWord = leftWords[outerIdx];
    for (int innerIdx = 0; innerIdx < 5; innerIdx++) {
      factmulm_u128 curVal = (factmulm_u128)leftWord * rightWords[innerIdx] + acc[innerIdx] + carryVal;
      acc[innerIdx] = (factmulm_u64)curVal;
      carryVal = curVal >> 64;
    }
    acc[5] += (factmulm_u64)carryVal;
    factmulm_u64 multWord = acc[0] * factmulm_mont_inv;
    carryVal = ((factmulm_u128)multWord * factmulm_mod[0] + acc[0]) >> 64;
    for (int innerIdx = 1; innerIdx < 5; innerIdx++) {
      factmulm_u128 curVal = (factmulm_u128)multWord * factmulm_mod[innerIdx] + acc[innerIdx] + carryVal;
      acc[innerIdx - 1] = (factmulm_u64)curVal;
      carryVal = curVal >> 64;
    }
    factmulm_u128 topVal = (factmulm_u128)acc[5] + carryVal;
    acc[4] = (factmulm_u64)topVal;
    acc[5] = (factmulm_u64)(topVal >> 64);
  }
  int needSub = (acc[5] != 0ULL);
  if (!needSub) {
    for (int idx = 4; idx >= 0; idx--) {
      if (acc[idx] != factmulm_mod[idx]) {
        needSub = (acc[idx] > factmulm_mod[idx]);
        break;
      }
      if (idx == 0) {
        needSub = 1;
      }
    }
  }
  if (needSub) {
    factmulm_u64 borrowVal = 0ULL;
    for (int idx = 0; idx < 5; idx++) {
      factmulm_u128 diffVal = (factmulm_u128)acc[idx] - factmulm_mod[idx] - borrowVal;
      outWords[idx] = (factmulm_u64)diffVal;
      borrowVal = (factmulm_u64)((diffVal >> 127) & 1ULL);
    }
  } else {
    factmulm_copy(acc, outWords);
  }
}

static inline void factmulm_mul_small(factmulm_u64 *targetWords, factmulm_u64 factorVal) {
  factmulm_u128 carryVal = 0;
  for (int idx = 0; idx < 5; idx++) {
    factmulm_u128 curVal = (factmulm_u128)targetWords[idx] * factorVal + carryVal;
    targetWords[idx] = (factmulm_u64)curVal;
    carryVal = curVal >> 64;
  }
}

static void factmulm_step_forward(factmulm_u64 *factWords, factmulm_u64 *prodWords, factmulm_u64 lowVal, factmulm_u64 highVal) {
  factmulm_u64 tempWords[5];
  factmulm_u64 stepCount = 0ULL;
  for (factmulm_u64 factorVal = lowVal; factorVal <= highVal; factorVal++) {
    factmulm_mul_small(factWords, factorVal);
    factmulm_mont_mul(prodWords, factWords, tempWords);
    factmulm_copy(tempWords, prodWords);
    stepCount++;
    if ((stepCount & 1ULL) == 0ULL) {
      factmulm_mont_mul(factWords, factmulm_mont_one, tempWords);
      factmulm_copy(tempWords, factWords);
    }
  }
}

static void factmulm_step_backward(factmulm_u64 *denomWords, factmulm_u64 lowVal, factmulm_u64 highVal) {
  factmulm_u64 accWords[5];
  factmulm_u64 tempWords[5];
  factmulm_copy(factmulm_mont_one, accWords);
  factmulm_copy(factmulm_mont_one, denomWords);
  factmulm_u64 stepCount = 0ULL;
  for (factmulm_u64 factorVal = highVal; factorVal >= lowVal; factorVal--) {
    factmulm_mul_small(accWords, factorVal);
    factmulm_mont_mul(denomWords, accWords, tempWords);
    factmulm_copy(tempWords, denomWords);
    stepCount++;
    if ((stepCount & 1ULL) == 0ULL) {
      factmulm_mont_mul(accWords, factmulm_mont_one, tempWords);
      factmulm_copy(tempWords, accWords);
    }
  }
}

static void factmulm_mod_pow(const factmulm_u64 *baseWords, const factmulm_u64 *expWords, factmulm_u64 *outWords) {
  factmulm_u64 curWords[5];
  factmulm_u64 resWords[5];
  factmulm_u64 tempWords[5];
  factmulm_copy(baseWords, curWords);
  factmulm_copy(factmulm_mont_one, resWords);
  int topWord = 4;
  while (topWord > 0 && expWords[topWord] == 0ULL) {
    topWord--;
  }
  for (int wordIdx = 0; wordIdx <= topWord; wordIdx++) {
    factmulm_u64 bits = expWords[wordIdx];
    for (int bitIdx = 0; bitIdx < 64; bitIdx++) {
      if (wordIdx == topWord && bits == 0ULL) {
        break;
      }
      if (bits & 1ULL) {
        factmulm_mont_mul(resWords, curWords, tempWords);
        factmulm_copy(tempWords, resWords);
      }
      bits >>= 1;
      if (wordIdx < topWord || bits != 0ULL) {
        factmulm_mont_mul(curWords, curWords, tempWords);
        factmulm_copy(tempWords, curWords);
      }
    }
  }
  factmulm_copy(resWords, outWords);
}
""".}

proc montMul(leftWords, rightWords, outWords: ptr uint64) {.importc: "factmulm_mont_mul", nodecl.}
proc stepForward(factWords, prodWords: ptr uint64; lowVal, highVal: uint64) {.importc: "factmulm_step_forward", nodecl.}
proc stepBackward(denomWords: ptr uint64; lowVal, highVal: uint64) {.importc: "factmulm_step_backward", nodecl.}
proc modPow(baseWords, expWords, outWords: ptr uint64) {.importc: "factmulm_mod_pow", nodecl.}

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int) =
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  if rem == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc appendBigWords(value: BigWords) =
  var workWords = value
  var revDigits: array[96, char]
  var digitCount = 0
  while (workWords[0] or workWords[1] or workWords[2] or workWords[3] or workWords[4]) != 0'u64:
    var rem = 0'u64
    for wordIdx in countdown(wordCount - 1, 0):
      let wordVal = workWords[wordIdx]
      let hiHalf = (rem shl 32) or (wordVal shr 32)
      let hiQuot = hiHalf div 10'u64
      rem = hiHalf - hiQuot * 10'u64
      let loHalf = (rem shl 32) or (wordVal and 0xffffffff'u64)
      let loQuot = loHalf div 10'u64
      rem = loHalf - loQuot * 10'u64
      workWords[wordIdx] = (hiQuot shl 32) or loQuot
    revDigits[digitCount] = char(firstDigitCode + int(rem))
    inc digitCount
  if digitCount == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeCaseLine(caseIndex: int; answer: BigWords) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< casePrefix.len:
    outputBuf[outputPos] = casePrefix[idx]
    inc outputPos
  appendInt(caseIndex)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendBigWords(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc initDigitMap() =
  for idx in 0 ..< baseAlphabet.len:
    digitMap[ord(baseAlphabet[idx])] = uint64(idx)

proc decodeValue(rowIdx, startCol: int; outWords: var BigWords) =
  for wordIdx in 0 ..< wordCount:
    outWords[wordIdx] = 0'u64
  for charOffset in 0 ..< valueChars:
    let digitVal = digitMap[ord(checkpointRows[rowIdx][startCol + charOffset])]
    var carryVal = digitVal
    for wordIdx in 0 ..< wordCount:
      let curWord = outWords[wordIdx]
      let loPart = curWord and 0xffffffff'u64
      let hiPart = curWord shr 32
      let loProd = loPart * baseRadix + carryVal
      let hiProd = hiPart * baseRadix + (loProd shr 32)
      outWords[wordIdx] = (hiProd shl 32) or (loProd and 0xffffffff'u64)
      carryVal = hiProd shr 32

proc loadCheckpoint(checkpointIdx: int; factMont, prodMont: var BigWords) =
  if checkpointIdx == 0:
    factMont = montOneWords
    prodMont = montOneWords
    return
  let storedIdx = checkpointIdx - 1
  let rowIdx = storedIdx div entriesPerRow
  let colIdx = (storedIdx - rowIdx * entriesPerRow) * entryChars
  var rawFact: BigWords
  var rawProd: BigWords
  decodeValue(rowIdx, colIdx, rawFact)
  decodeValue(rowIdx, colIdx + valueChars, rawProd)
  montMul(addr rawFact[0], addr montR2Words[0], addr factMont[0])
  montMul(addr rawProd[0], addr montR2Words[0], addr prodMont[0])

proc solveQuery(targetN: int): BigWords =
  let floorIdx = targetN div checkpointStep
  let remainder = targetN - floorIdx * checkpointStep
  var factMont: BigWords
  var prodMont: BigWords
  var ansMont: BigWords
  if remainder <= halfStep:
    loadCheckpoint(floorIdx, factMont, prodMont)
    if remainder > 0:
      let lowVal = uint64(floorIdx * checkpointStep + 1)
      stepForward(addr factMont[0], addr prodMont[0], lowVal, uint64(targetN))
    ansMont = prodMont
  else:
    let ceilIdx = floorIdx + 1
    let anchorN = ceilIdx * checkpointStep
    let dist = anchorN - targetN
    loadCheckpoint(ceilIdx, factMont, prodMont)
    var invFactMont: BigWords
    var invPowMont: BigWords
    var expDist: BigWords = [uint64(dist), 0'u64, 0'u64, 0'u64, 0'u64]
    modPow(addr factMont[0], addr modMinusTwoWords[0], addr invFactMont[0])
    modPow(addr invFactMont[0], addr expDist[0], addr invPowMont[0])
    var denomMont: BigWords
    if dist >= 2:
      stepBackward(addr denomMont[0], uint64(targetN + 2), uint64(anchorN))
    else:
      denomMont = montOneWords
    var tempMont: BigWords
    montMul(addr prodMont[0], addr denomMont[0], addr tempMont[0])
    montMul(addr tempMont[0], addr invPowMont[0], addr ansMont[0])
  montMul(addr ansMont[0], addr oneWords[0], addr result[0])

proc main() =
  initDigitMap()
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseIndex in 1 .. testCount:
    var targetN = 0
    if not readNextInt(targetN):
      break
    let answer = solveQuery(targetN)
    writeCaseLine(caseIndex, answer)
  flushOutput()

main()
