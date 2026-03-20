<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     언어 공통 유틸리티 함수
     ============================================================ -->

<!-- camelCase → snake_case -->
<xsl:function name="kmd:snake" as="xs:string">
  <xsl:param name="name" as="xs:string"/>
  <xsl:variable name="pass1" select="replace($name, '([a-z0-9])([A-Z])', '$1_$2')"/>
  <xsl:variable name="pass2" select="replace($pass1, '([A-Z]+)([A-Z][a-z])', '$1_$2')"/>
  <xsl:value-of select="lower-case($pass2)"/>
</xsl:function>

<!-- capitalize first letter -->
<xsl:function name="kmd:cap" as="xs:string">
  <xsl:param name="s" as="xs:string"/>
  <xsl:value-of select="concat(upper-case(substring($s,1,1)), substring($s,2))"/>
</xsl:function>

<!-- uncapitalize first letter -->
<xsl:function name="kmd:uncap" as="xs:string">
  <xsl:param name="s" as="xs:string"/>
  <xsl:value-of select="concat(lower-case(substring($s,1,1)), substring($s,2))"/>
</xsl:function>

<!-- 배열 타입에서 기본 타입 추출: "Type[]" → "Type" -->
<xsl:function name="kmd:base_type" as="xs:string">
  <xsl:param name="type" as="xs:string"/>
  <xsl:choose>
    <xsl:when test="ends-with($type, '[]')">
      <xsl:value-of select="substring($type, 1, string-length($type) - 2)"/>
    </xsl:when>
    <xsl:when test="contains($type, '&lt;&gt;')">
      <xsl:value-of select="substring-before($type, '&lt;&gt;')"/>
    </xsl:when>
    <xsl:otherwise><xsl:value-of select="$type"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- Rust/Go 예약어 이스케이프 -->
<xsl:function name="kmd:rs_ident" as="xs:string">
  <xsl:param name="name" as="xs:string"/>
  <xsl:variable name="snake" select="kmd:snake($name)"/>
  <xsl:choose>
    <xsl:when test="$snake = ('type','match','self','super','move','ref','fn','mod','use','pub','crate','impl','trait','struct','enum','const','static','let','mut','as','if','else','for','while','loop','return','break','continue','where','in','extern','unsafe','async','await','dyn','abstract','become','box','do','final','macro','override','priv','typeof','unsized','virtual','yield')">
      <xsl:value-of select="concat('r#', $snake)"/>
    </xsl:when>
    <xsl:otherwise><xsl:value-of select="$snake"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<xsl:function name="kmd:go_ident" as="xs:string">
  <xsl:param name="name" as="xs:string"/>
  <xsl:variable name="snake" select="kmd:snake($name)"/>
  <xsl:choose>
    <xsl:when test="$snake = ('type','func','var','const','import','package','interface','map','range','select','case','chan','default','defer','go','goto','fallthrough','struct','switch','break','continue','else','for','if','return')">
      <xsl:value-of select="concat($snake, '_')"/>
    </xsl:when>
    <xsl:otherwise><xsl:value-of select="$snake"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- 기본 타입 여부 판별 -->
<xsl:function name="kmd:is_primitive" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:sequence select="$type = ('String','int','int64','float','double','boolean','void')"/>
</xsl:function>

<!-- remoteClass 여부 판별 -->
<xsl:function name="kmd:is_remote_class" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:sequence select="$type = $remote_names"/>
</xsl:function>

<!-- defaultValue → Python 리터럴 변환 -->
<xsl:function name="kmd:pydefault" as="xs:string">
  <xsl:param name="dv"/>
  <xsl:choose>
    <xsl:when test="$dv instance of xs:boolean">
      <xsl:value-of select="if ($dv) then 'True' else 'False'"/>
    </xsl:when>
    <xsl:when test="$dv instance of xs:integer or $dv instance of xs:decimal or $dv instance of xs:double">
      <xsl:value-of select="string($dv)"/>
    </xsl:when>
    <xsl:when test="$dv instance of xs:string">
      <xsl:value-of select="concat('&quot;', $dv, '&quot;')"/>
    </xsl:when>
    <xsl:when test="$dv instance of map(*)">None</xsl:when>
    <xsl:when test="$dv instance of array(*)">None</xsl:when>
    <xsl:otherwise>None</xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- kmd 타입의 qualifiedName (JS constructorParams용) -->
<xsl:function name="kmd:qualname" as="xs:string">
  <xsl:param name="type" as="xs:string"/>
  <xsl:choose>
    <xsl:when test="kmd:is_primitive($type)"><xsl:value-of select="$type"/></xsl:when>
    <xsl:when test="ends-with($type, '[]')">
      <xsl:value-of select="kmd:qualname(substring($type, 1, string-length($type) - 2))"/>
    </xsl:when>
    <xsl:when test="contains($type, '&lt;&gt;')">
      <xsl:value-of select="kmd:qualname(substring-before($type, '&lt;&gt;'))"/>
    </xsl:when>
    <xsl:otherwise><xsl:value-of select="$type"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- ============================================================
     위상 정렬 (complexTypes REGISTER용)
     ============================================================ -->
<xsl:template name="topo-sort-registers">
  <xsl:param name="remaining" as="map(*)*"/>
  <xsl:param name="emitted_names" as="xs:string*"/>
  <xsl:param name="depth" as="xs:integer"/>

  <xsl:if test="count($remaining) &gt; 0 and $depth &lt; 20">
    <xsl:variable name="ready" as="map(*)*">
      <xsl:for-each select="$remaining">
        <xsl:variable name="r" select="."/>
        <xsl:variable name="has_ext" select="map:contains($r, 'extends') and string($r?extends) != ''"/>
        <xsl:variable name="all_remaining_names" as="xs:string*">
          <xsl:for-each select="$remaining">
            <xsl:value-of select=".?name"/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="ext_in_remaining" select="$has_ext and (string($r?extends) = $all_remaining_names)"/>
        <xsl:if test="not($has_ext) or (string($r?extends) = $emitted_names) or not($ext_in_remaining)">
          <xsl:sequence select="$r"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:variable>

    <xsl:variable name="ready_names" as="xs:string*">
      <xsl:for-each select="$ready">
        <xsl:value-of select=".?name"/>
      </xsl:for-each>
    </xsl:variable>

    <xsl:sequence select="$ready"/>

    <xsl:variable name="next_remaining" as="map(*)*">
      <xsl:for-each select="$remaining">
        <xsl:if test="not(string(.?name) = $ready_names)">
          <xsl:sequence select="."/>
        </xsl:if>
      </xsl:for-each>
    </xsl:variable>

    <xsl:if test="count($next_remaining) &gt; 0">
      <xsl:call-template name="topo-sort-registers">
        <xsl:with-param name="remaining" select="$next_remaining"/>
        <xsl:with-param name="emitted_names" select="($emitted_names, $ready_names)"/>
        <xsl:with-param name="depth" select="$depth + 1"/>
      </xsl:call-template>
    </xsl:if>
  </xsl:if>
  <xsl:if test="count($remaining) &gt; 0 and $depth &gt;= 20">
    <xsl:sequence select="$remaining"/>
  </xsl:if>
</xsl:template>

<!-- 위상 정렬 (events / remoteClasses용) -->
<xsl:template name="topo-sort-items">
  <xsl:param name="remaining" as="map(*)*"/>
  <xsl:param name="emitted_names" as="xs:string*"/>
  <xsl:param name="depth" as="xs:integer"/>

  <xsl:if test="count($remaining) &gt; 0 and $depth &lt; 20">
    <xsl:variable name="ready" as="map(*)*">
      <xsl:for-each select="$remaining">
        <xsl:variable name="r" select="."/>
        <xsl:variable name="has_ext" select="map:contains($r, 'extends') and string($r?extends) != ''"/>
        <xsl:variable name="all_remaining_names" as="xs:string*">
          <xsl:for-each select="$remaining">
            <xsl:value-of select=".?name"/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="ext_in_remaining" select="$has_ext and (string($r?extends) = $all_remaining_names)"/>
        <xsl:if test="not($has_ext) or (string($r?extends) = $emitted_names) or not($ext_in_remaining)">
          <xsl:sequence select="$r"/>
        </xsl:if>
      </xsl:for-each>
    </xsl:variable>

    <xsl:variable name="ready_names" as="xs:string*">
      <xsl:for-each select="$ready">
        <xsl:value-of select=".?name"/>
      </xsl:for-each>
    </xsl:variable>

    <xsl:sequence select="$ready"/>

    <xsl:variable name="next_remaining" as="map(*)*">
      <xsl:for-each select="$remaining">
        <xsl:if test="not(string(.?name) = $ready_names)">
          <xsl:sequence select="."/>
        </xsl:if>
      </xsl:for-each>
    </xsl:variable>

    <xsl:if test="count($next_remaining) &gt; 0">
      <xsl:call-template name="topo-sort-items">
        <xsl:with-param name="remaining" select="$next_remaining"/>
        <xsl:with-param name="emitted_names" select="($emitted_names, $ready_names)"/>
        <xsl:with-param name="depth" select="$depth + 1"/>
      </xsl:call-template>
    </xsl:if>
  </xsl:if>
  <xsl:if test="count($remaining) &gt; 0 and $depth &gt;= 20">
    <xsl:sequence select="$remaining"/>
  </xsl:if>
</xsl:template>

</xsl:stylesheet>
